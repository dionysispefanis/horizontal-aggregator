from datetime import datetime

from pydantic import BaseModel


# One profile as returned by GET /profiles/{id}
# For anonymous profiles the description is None, so the raw text is never shown
class ProfileDetail(BaseModel):
    id: int
    source: str
    profile_type: str
    name: str
    industry: str | None
    region: str | None
    skills: list[str]
    services: list[str]
    needs: list[str]
    description: str | None
    source_url: str | None
    profile_url: str | None
    updated_at: datetime | None
    synced_at: datetime
    anonymous: bool
    cluster_id: int | None
    cluster_label: str | None

# One profile in a list (a card): short fields only, no full description
# The snippet is the start of the description, and None for anonymous profiles
class ProfileSummary(BaseModel):
    id: int
    source: str
    profile_type: str
    name: str
    industry: str | None
    region: str | None
    skills: list[str]
    snippet: str | None
    anonymous: bool


# One page of results, with the total number of profiles for the pager
class ProfilePage(BaseModel):
    items: list[ProfileSummary]
    total: int
    page: int
    page_size: int