from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.core.auth import get_current_user_id
from app.core.database import get_db
from app.schemas.catalog import LessonDetailResponse
from app.schemas.common import SuccessResponse
from app.schemas.progress import (
    LessonCompleteResponse,
    LessonProgressResponse,
    LessonProgressUpdateRequest,
)
from app.services.catalog_service import CatalogService
from app.services.progress_service import ProgressService

router = APIRouter(prefix="/api/v1/lessons", tags=["lessons"])


class LessonCompleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


def get_catalog_service(session: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(session)


def get_progress_service(session: Annotated[Session, Depends(get_db)]) -> ProgressService:
    return ProgressService(session)


@router.get("/{lesson_id}", response_model=SuccessResponse[LessonDetailResponse])
def read_lesson(
    lesson_id: UUID,
    _user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[CatalogService, Depends(get_catalog_service)],
) -> SuccessResponse[LessonDetailResponse]:
    return SuccessResponse(data=service.get_lesson(lesson_id))


@router.get("/{lesson_id}/progress", response_model=SuccessResponse[LessonProgressResponse])
def read_progress(
    lesson_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProgressService, Depends(get_progress_service)],
) -> SuccessResponse[LessonProgressResponse]:
    return SuccessResponse(data=service.get_progress(user_id, lesson_id))


@router.put("/{lesson_id}/progress", response_model=SuccessResponse[LessonProgressResponse])
def update_progress(
    lesson_id: UUID,
    payload: LessonProgressUpdateRequest,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProgressService, Depends(get_progress_service)],
) -> SuccessResponse[LessonProgressResponse]:
    return SuccessResponse(data=service.update_progress(user_id, lesson_id, payload.current_step))


@router.post("/{lesson_id}/complete", response_model=SuccessResponse[LessonCompleteResponse])
def complete_lesson(
    lesson_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProgressService, Depends(get_progress_service)],
    _payload: LessonCompleteRequest | None = None,
) -> SuccessResponse[LessonCompleteResponse]:
    return SuccessResponse(data=service.complete_lesson(user_id, lesson_id))
