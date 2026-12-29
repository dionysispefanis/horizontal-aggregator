from datetime import datetime

from pydantic import BaseModel


# Full profile as returned by GET /profiles/{id}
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


# Short profile used in the results list of GET /profiles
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


# One page of results plus the total number of matches
class ProfilePage(BaseModel):
    items: list[ProfileSummary]
    total: int
    page: int
    page_size: int


# Values the UI can offer in its filter dropdowns (GET /filters)
class FiltersResponse(BaseModel):
    profile_types: list[str]
    sources: list[str]
    industries: list[str]


# A short profile plus its similarity score (0 to 1, higher = more similar)
class SimilarProfile(ProfileSummary):
    score: float


# Response of GET /profiles/{id}/similar
class SimilarResponse(BaseModel):
    items: list[SimilarProfile]


# One bar of an analytics chart: a label and how many profiles it has
class CountItem(BaseModel):
    label: str
    count: int


# Response of GET /stats (numbers for the Analytics page)
class StatsResponse(BaseModel):
    total: int
    by_source: list[CountItem]
    by_type: list[CountItem]
    by_industry: list[CountItem]
    by_region: list[CountItem]