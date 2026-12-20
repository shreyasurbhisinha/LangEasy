from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class LessonProgressResponse(BaseModel):
    lesson_id: UUID
    status: str
    current_step: int
    completed_at: datetime | None


class LessonProgressUpdateRequest(BaseModel):
    current_step: int = Field(ge=0)


class LessonCompleteResponse(BaseModel):
    lesson_id: UUID
    status: str
    current_step: int
    completed_at: datetime | None
    xp_awarded: int
    already_completed: bool
