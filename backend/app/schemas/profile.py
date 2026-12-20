from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ProfileResponse(BaseModel):
    id: UUID
    display_name: str | None
    timezone: str
    created_at: datetime


class ProfileUpdateRequest(BaseModel):
    display_name: str | None = Field(default=None, max_length=80)
    timezone: str | None = Field(default=None, min_length=1, max_length=64)


class LearningProfileResponse(BaseModel):
    explanation_language_code: str
    target_language_code: str
    level: str
    daily_goal_minutes: int
    timezone: str
    is_active: bool


class LearningProfileUpdateRequest(BaseModel):
    explanation_language_code: str = Field(min_length=2, max_length=10)
    target_language_code: str = Field(min_length=2, max_length=10)
    level: str = Field(default="A1", min_length=2, max_length=10)
    daily_goal_minutes: int
    timezone: str = Field(min_length=1, max_length=64)
