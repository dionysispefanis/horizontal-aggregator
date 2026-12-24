import json
import re
import time
import urllib.parse
import urllib.request
from html import unescape
from collections.abc import Iterator
import hashlib
from datetime import datetime, timezone

from aggregator.schemas import ProfileIn
from aggregator.connectors.base import Connector

LOOKBACK_DAYS = 35

SOURCE_URL = "https://news.ycombinator.com"
MAX_NAME = 80

API = "https://hn.algolia.com/api/v1/"
PAUSE = 0.2
RETRIES = 3

# Emails and links
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LINK = re.compile(r"(?:https?://|www\.)\S+")


# Turns the HTML of a post into plain text, one paragraph per line
def html_to_text(html: str) -> str:
    text = html.replace("<p>", "\n")
    text = re.sub(r"<[^>]+>", "", text)
    return unescape(text)


# Removes emails and links, then drops the lines that are left empty
# or with only a label (like "Email:" or "CV: · ·")
def remove_contacts(text: str) -> str:
    lines = []
    for line in text.split("\n"):
        line = LINK.sub("", EMAIL.sub("", line)).strip()
        if not re.search(r"\w", line):
            continue
        label, colon, value = line.partition(":")
        if colon and not re.search(r"\w", value):
            continue
        lines.append(line)
    return "\n".join(lines)



# Turns a name into an id-like text: lowercase letters and digits joined by "-"
def slugify(name: str) -> str:
    return re.sub(r"[\W_]+", "-", name.lower()).strip("-")


# Splits the first line of a hiring post: "Company | role | location | ..."
def hiring_parts(text: str) -> list[str]:
    first_line = text.split("\n")[0]
    return [part.strip() for part in first_line.split("|")]


# Reads the "Label: value" lines of a post into a dictionary (labels in lowercase)
def read_labels(text: str) -> dict[str, str]:
    labels = {}
    for line in text.split("\n"):
        label, colon, value = line.partition(":")
        if colon:
            labels.setdefault(label.strip().lower(), value.strip())
    return labels


# Splits a list written as "a, b; c" into a clean list (at most 20 items)
def split_list(text: str) -> list[str]:
    items = re.split(r"[,;]", text)
    return [item.strip() for item in items if item.strip()][:20]




# Sends one request to the HN API and returns the answer
# If the request fails, it waits longer each time (1s, 2s) and tries again
def ask(path: str, **params) -> dict:
    url = API + path + "?" + urllib.parse.urlencode(params)
    for attempt in range(RETRIES):
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = json.load(response)
            time.sleep(PAUSE)
            return data
        except OSError:
            if attempt == RETRIES - 1:
                raise
            time.sleep(2**attempt)


# Tells which kind of thread a title belongs to 
def kind_of(title: str) -> str:
    title = title.strip().lower()
    if title.startswith("ask hn: who is hiring"):
        return "hiring"
    if title.startswith("ask hn: who wants to be hired"):
        return "wants_to_be_hired"
    if title.startswith("ask hn: freelancer"):
        return "freelancer"
    return "other"


# Returns the monthly threads of the whoishiring account created after from_i
# With from_i = 0 there is no date filter
def list_threads(from_i: int = 0) -> list[dict]:
    params = {"tags": "story,author_whoishiring", "hitsPerPage": 1000}
    if from_i:
        params["numericFilters"] = f"created_at_i>{from_i}"
    data = ask("search_by_date", **params)
    return [
        {
            "id": int(hit["objectID"]),
            "kind": kind_of(hit["title"]),
            "title": hit["title"],
            "created_at_i": hit["created_at_i"],
        }
        for hit in data["hits"]
    ]



# Yields the top-level comments of a thread that are newer than since_i, newest first
# The API gives at most page_size comments per request. When a request is full,
# we ask again for the comments up to the oldest time we got
def thread_comments(
    story_id: int, since_i: int = 0, page_size: int = 1000
) -> Iterator[dict]:
    upper = None
    while True:
        filters = []
        if since_i:
            filters.append(f"created_at_i>{since_i}")
        if upper is not None:
            filters.append(f"created_at_i<={upper}")
        params = {"tags": f"comment,story_{story_id}", "hitsPerPage": page_size}
        if filters:
            params["numericFilters"] = ",".join(filters)

        hits = ask("search_by_date", **params)["hits"]
        for hit in hits:
            if hit["parent_id"] == story_id:
                yield hit
        if len(hits) < page_size:
            return

        oldest = min(hit["created_at_i"] for hit in hits)
        if oldest == upper:
            return
        upper = oldest





# Returns the cleaned text of a post (no HTML, emails or links)
def post_text(post: dict) -> str:
    return remove_contacts(html_to_text(post.get("comment_text") or ""))


# Builds a company profile from a hiring post ("Company | role | ..."), or None
def hiring_profile(post: dict, thread: dict) -> ProfileIn | None:
    text = post_text(post)
    parts = hiring_parts(text)
    name = parts[0]
    slug = slugify(name)
    if len(parts) < 2 or not slug or len(name) > MAX_NAME:
        return None
    profile = ProfileIn(
        source="hn",
        source_id=f"company:{slug}",
        profile_type="sme",
        name=name,
        description=text,
        needs=[parts[1]] if parts[1] else [],
        source_url=SOURCE_URL,
        profile_url=f"{SOURCE_URL}/item?id={thread['id']}",
        updated_at=datetime.fromtimestamp(post["created_at_i"], tz=timezone.utc),
        attributes={"thread": thread["title"]},
    )
    profile.content_hash = profile.compute_hash()
    return profile


# Builds an anonymous freelancer profile from a "wants to be hired" post, or None
# The username is only used to make a hash, it is not stored
def freelancer_profile(post: dict, thread: dict) -> ProfileIn | None:
    text = post_text(post)
    author = post.get("author")
    if not text or not author:
        return None
    digest = hashlib.sha256(author.encode("utf-8")).hexdigest()
    labels = read_labels(text)
    profile = ProfileIn(
        source="hn",
        source_id=f"person:{digest[:16]}",
        profile_type="freelancer",
        name=f"Freelancer #{digest[:6]}",
        description=text,
        region=labels.get("location") or None,
        skills=split_list(labels.get("technologies", "")),
        source_url=SOURCE_URL,
        profile_url=f"{SOURCE_URL}/item?id={thread['id']}",
        updated_at=datetime.fromtimestamp(post["created_at_i"], tz=timezone.utc),
        attributes={"anonymous": True, "thread": thread["title"]},
    )
    profile.content_hash = profile.compute_hash()
    return profile




# Which builder to use for each kind of thread
BUILDERS = {
    "hiring": hiring_profile,
    "wants_to_be_hired": freelancer_profile,
}


class HNConnector(Connector):
    name = "hn"

    # Reads the monthly threads (newest first) and yields one profile per company/person
    # since=None means a full import; otherwise only recent threads and new comments
    def fetch(self, since: datetime | None = None) -> Iterator[ProfileIn]:
        since_i = 0
        if since is not None:
            since_i = int(since.replace(tzinfo=timezone.utc).timestamp())
        from_i = max(since_i - LOOKBACK_DAYS * 86400, 0)

        seen = set()
        for thread in list_threads(from_i):
            make = BUILDERS.get(thread["kind"])
            if make is None:
                continue
            for post in thread_comments(thread["id"], since_i):
                profile = make(post, thread)
                if profile is None or profile.source_id in seen:
                    continue
                seen.add(profile.source_id)
                yield profile