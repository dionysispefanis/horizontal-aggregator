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