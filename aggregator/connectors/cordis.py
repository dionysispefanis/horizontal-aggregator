import csv
from pathlib import Path
from collections import Counter
from aggregator.schemas import ProfileIn
from datetime import datetime
from aggregator.connectors.base import Connector


# Getting the fields that are needed from project.csv
# Some rows in the file are broken (a stray ";" inside the text shifts the columns)
# They are recognized by a date that does not start with a year, and are skipped
def read_projects(folder: Path) -> dict[str, dict]:
    projects = {}
    with open(folder / "project.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            updated = row.get("contentUpdateDate", "")
            if updated and not updated[:4].isdigit():
                continue
            projects[row["id"]] = {
                "objective": row["objective"].strip(),
                "keywords": row.get("keywords", ""),
                "start_date": row.get("startDate", ""),
                "updated": updated,
            }
    return projects


# Getting the fields that are needed from euroSciVoc.csv
def read_topics(folder: Path) -> dict[str, list[tuple[str, str]]]:
    topics = {}
    with open(folder / "euroSciVoc.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            path = row["euroSciVocPath"].strip("/")
            topics.setdefault(row["projectID"], []).append((path, row["euroSciVocTitle"]))
    return topics


# Getting the fields that are needed from organization.csv
# One entry per company, with the list of its projects
def read_organizations(folder: Path) -> dict[str, dict]:
    orgs = {}
    with open(folder / "organization.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter=";"):
            org = orgs.setdefault(row["organisationID"], {
                "name": row["name"].strip(),
                "city": row.get("city", "").strip(),
                "country": row.get("country", "").strip(),
                "url": row.get("organizationURL", "").strip(),
                "activity_type": row.get("activityType", ""),
                "is_sme": False,
                "project_ids": [],
            })
            if row.get("SME", "").lower() == "true":
                org["is_sme"] = True
            org["project_ids"].append(row["projectID"])
    return orgs


# The three CORDIS programmes, one folder each
PROGRAMMES = ("h2020", "fp7", "horizon")


# Reading all three programmes and merging them
# A company found in more than one programme becomes one entry with all its projects
def read_all(base: Path):
    projects, topics, orgs = {}, {}, {}
    for name in PROGRAMMES:
        folder = base / name
        projects.update(read_projects(folder))
        topics.update(read_topics(folder))
        for org_id, org in read_organizations(folder).items():
            if org_id in orgs:
                orgs[org_id]["is_sme"] = orgs[org_id]["is_sme"] or org["is_sme"]
                orgs[org_id]["project_ids"].extend(org["project_ids"])
            else:
                orgs[org_id] = org
    return projects, topics, orgs


# Deciding if a company is kept: only SMEs that are private companies (PRC)
def is_wanted(org: dict) -> bool:
    return org["is_sme"] and org["activity_type"] == "PRC"


# Building one description from the objectives of the company's projects
# Newest project first, no duplicates, cut at max_chars
def pick_description(project_ids: list[str], projects: dict, max_chars: int = 2000) -> str:
    unique_ids = {pid for pid in project_ids if pid in projects}
    ordered = sorted(unique_ids, key=lambda pid: (projects[pid]["start_date"], pid), reverse=True)
    texts = []
    for pid in ordered:
        text = projects[pid]["objective"]
        if text and text not in texts:
            texts.append(text)
    return "\n\n".join(texts)[:max_chars]


# Picking the skills of a company from the topics of its projects
# The most frequent topic titles first, at most max_skills
def pick_skills(project_ids: list[str], topics: dict, max_skills: int = 10) -> list[str]:
    counts = Counter(title for pid in set(project_ids) for _, title in topics.get(pid, []))
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [title for title, _ in ranked[:max_skills]]


# Picking the industry of a company: the most frequent field in its projects
# Only the first two levels of the path are used
def pick_industry(project_ids: list[str], topics: dict) -> str | None:
    counts = Counter("/".join(path.split("/")[:2]) for pid in set(project_ids) for path, _ in topics.get(pid, []))
    if not counts:
        return None
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]



# Building the profile of one company in the common schema
# The content_hash is added at the end
def build_profile(org_id: str, org: dict, projects: dict, topics: dict) -> ProfileIn:
    ids = org["project_ids"]
    updated = max((projects[pid]["updated"] for pid in set(ids) if pid in projects), default="")
    profile = ProfileIn(
        source="cordis",
        source_id=org_id,
        profile_type="sme",
        name=org["name"],
        description=pick_description(ids, projects) or None,
        industry=pick_industry(ids, topics),
        region=", ".join(part for part in (org["city"], org["country"]) if part) or None,
        skills=pick_skills(ids, topics),
        source_url="https://cordis.europa.eu",
        profile_url=org["url"] or None,
        updated_at=updated or None,
        attributes={"activity_type": org["activity_type"], "project_count": len(set(ids))},
    )
    profile.content_hash = profile.compute_hash()
    return profile 


# Gives the profiles of all wanted companies one by one
def iter_profiles(base: Path):
    projects, topics, orgs = read_all(base)
    for org_id, org in orgs.items():
        if is_wanted(org):
            yield build_profile(org_id, org, projects, topics)


# The CORDIS connector, follows the contract of the base class
class CordisConnector(Connector):
    name = "cordis"

    def __init__(self, data_dir: Path = Path("data/samples/cordis")):
        self.data_dir = data_dir

    # Full import when since is None, otherwise only profiles updated after that date
    def fetch(self, since: datetime | None = None):
        for profile in iter_profiles(self.data_dir):
            if since and profile.updated_at and profile.updated_at <= since:
                continue
            yield profile