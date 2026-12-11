import hashlib
import json
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

ProfileType = Literal["sme", "young_entrepreneur", "freelancer"]


class ProfileIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    source: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    profile_type: ProfileType
    name: str = Field(min_length=1)
    description: str | None = None
    industry: str | None = None
    region: str | None = None
    skills: list[str] = []
    services: list[str] = []
    needs: list[str] = []
    source_url: str | None = None
    profile_url: str | None = None
    updated_at: datetime | None = None
    content_hash: str | None = None
    attributes: dict[str, Any] = {}

    # Fingerprint of the content: changes only when the profile content changes
    def compute_hash(self) -> str:
        data = self.model_dump(mode="json", exclude={"content_hash", "updated_at"})
        text = json.dumps(data, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(text.encode("utf-8")).hexdigest()