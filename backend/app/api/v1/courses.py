from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import get_current_user_id
from app.core.database import get_db
from app.schemas.catalog import CourseDetailResponse, PaginatedCourses
from app.schemas.common import SuccessResponse
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/api/v1/courses", tags=["courses"])


def get_catalog_service(session: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(session)


@router.get("", response_model=SuccessResponse[PaginatedCourses])
def list_courses(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[CatalogService, Depends(get_catalog_service)],
    target_language: str | None = None,
    explanation_language: str | None = None,
    level: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
) -> SuccessResponse[PaginatedCourses]:
    return SuccessResponse(
        data=service.list_courses(
            user_id,
            explanation_language,
            target_language,
            level,
            page,
            page_size,
        )
    )


@router.get("/{course_id}", response_model=SuccessResponse[CourseDetailResponse])
def read_course(
    course_id: UUID,
    _user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[CatalogService, Depends(get_catalog_service)],
) -> SuccessResponse[CourseDetailResponse]:
    return SuccessResponse(data=service.get_course(course_id))
