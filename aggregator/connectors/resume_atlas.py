import csv
import re
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

from aggregator.connectors.base import Connector
from aggregator.schemas import ProfileIn

DATASET_URL = "https://huggingface.co/datasets/ahmedheakl/resume-atlas"

# Words that start with http or www (the dots and slashes are already removed)
LINK = re.compile(r"\b(?:https?|www)\w*")

# Email-like words: 8+ letters ending in "com", like "gmailcom" (keeps "telecom")
EMAIL = re.compile(r"\b\w{5,}com\b")

# Phone-like numbers: 10 or more digits, with or without single spaces between them
PHONE = re.compile(r"\b\d(?:\s?\d){9,}\b")


# Removes links, email-like words and phone-like numbers from a resume text
# Names cannot be removed reliably, so they may remain
def clean_text(text: str) -> str:
    for pattern in (LINK, EMAIL, PHONE):
        text = pattern.sub(" ", text)
    return " ".join(text.split())


# Maps one resume to an anonymous freelancer ProfileIn and adds its content hash
def build_profile(number: int, category: str, text: str) -> ProfileIn:
    profile = ProfileIn(
        source="resume_atlas",
        source_id=str(number),
        profile_type="freelancer",
        name=f"{category} #{number}",
        description=text,
        industry=category or None,
        source_url=DATASET_URL,
        attributes={"anonymous": True},
    )
    profile.content_hash = profile.compute_hash()
    return profile


# Connector for the Resume Atlas dataset (one CSV file)
class ResumeAtlasConnector(Connector):
    name = "resume_atlas"

    # Remembers where the CSV file is
    def __init__(self, path: Path = Path("data/samples/resume_atlas/train.csv")):
        self.path = path

    # Yields one profile per distinct resume text
    # The file has no update date, so since is not used (the content hash decides what changed)
    def fetch(self, since: datetime | None = None) -> Iterator[ProfileIn]:
        seen = set()
        with open(self.path, encoding="utf-8", newline="") as f:
            for number, row in enumerate(csv.DictReader(f), start=1):
                text = clean_text(row["Text"])
                if not text or text in seen:
                    continue
                seen.add(text)
                yield build_profile(number, row["Category"], text)