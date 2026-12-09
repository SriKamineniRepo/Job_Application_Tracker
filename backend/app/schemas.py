from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["Wishlist", "Applied", "Interview", "Offer", "Rejected"]


class ApplicationBase(BaseModel):
    company: str = Field(min_length=1, max_length=120)
    role: str = Field(min_length=1, max_length=120)
    location: str | None = Field(default=None, max_length=120)
    status: Status = "Applied"
    applied_date: date | None = None
    job_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None


class ApplicationCreate(ApplicationBase):
    """Payload for POST (create) and PUT (full replace)."""


class ApplicationPatch(BaseModel):
    """Payload for PATCH: send only the fields you want to change."""

    company: str | None = Field(default=None, min_length=1, max_length=120)
    role: str | None = Field(default=None, min_length=1, max_length=120)
    location: str | None = Field(default=None, max_length=120)
    status: Status | None = None
    applied_date: date | None = None
    job_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None


class ApplicationOut(ApplicationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
