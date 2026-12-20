from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import get_current_user_id
from app.core.database import get_db
from app.schemas.catalog import PaginatedVocabulary, VocabularySummaryResponse
from app.schemas.common import SuccessResponse
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/api/v1/vocabulary", tags=["vocabulary"])


def get_catalog_service(session: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(session)


@router.get("", response_model=SuccessResponse[PaginatedVocabulary])
def list_vocabulary(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[CatalogService, Depends(get_catalog_service)],
    language_code: str | None = None,
    explanation_language_code: str | None = None,
    search: str | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=50),
) -> SuccessResponse[PaginatedVocabulary]:
    return SuccessResponse(
        data=service.list_vocabulary(
            user_id,
            language_code,
            explanation_language_code,
            search,
            page,
            page_size,
        )
    )


@router.get("/{vocabulary_id}", response_model=SuccessResponse[VocabularySummaryResponse])
def read_vocabulary(
    vocabulary_id: UUID,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[CatalogService, Depends(get_catalog_service)],
    explanation_language_code: str | None = None,
) -> SuccessResponse[VocabularySummaryResponse]:
    return SuccessResponse(
        data=service.get_vocabulary(user_id, vocabulary_id, explanation_language_code)
    )
