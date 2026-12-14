import json
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from aggregator.connectors.base import Connector
from aggregator.schemas import ProfileIn

# Only companies that are still running
WANTED_STATUSES = ("Active", "Public")


# Keeps companies that are Active or Public and have a name and a description
def is_wanted(company: dict) -> bool:
    return (
        company.get("status") in WANTED_STATUSES
        and bool(company.get("name"))
        and bool(company.get("long_description"))
    )


# Maps one YC company to a ProfileIn and adds its content hash
def build_profile(company: dict) -> ProfileIn:
    profile = ProfileIn(
        source="yc",
        source_id=str(company["id"]),
        profile_type="young_entrepreneur",
        name=company["name"],
        description=company["long_description"],
        industry=company.get("industry") or None,
        region=company.get("all_locations") or None,
        skills=company.get("tags") or [],
        source_url="https://www.ycombinator.com",
        profile_url=company.get("url") or None,
        attributes={
            "website": company.get("website"),
            "one_liner": company.get("one_liner"),
            "subindustry": company.get("subindustry"),
            "team_size": company.get("team_size"),
            "stage": company.get("stage"),
            "is_hiring": company.get("isHiring"),
            "batch": company.get("batch"),
            "status": company.get("status"),
        },
    )
    profile.content_hash = profile.compute_hash()
    return profile


# Connector for the Y Combinator companies list (one JSON file)
class YCConnector(Connector):
    name = "yc"

    # Remembers where the JSON file is
    def __init__(self, path: Path = Path("data/samples/yc/all.json")):
        self.path = path

    # Yields the wanted companies as profiles
    # YC has no update date, so since is not used (the content hash decides what changed)
    def fetch(self, since: datetime | None = None) -> Iterator[ProfileIn]:
        with open(self.path, encoding="utf-8") as f:
            companies = json.load(f)
        for company in companies:
            if is_wanted(company):
                yield build_profile(company)