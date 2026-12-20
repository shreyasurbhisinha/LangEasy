from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.catalog import LanguagePairResponse, LanguageResponse
from app.schemas.common import SuccessResponse
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/api/v1/languages", tags=["languages"])


def get_catalog_service(session: Annotated[Session, Depends(get_db)]) -> CatalogService:
    return CatalogService(session)


@router.get("", response_model=SuccessResponse[list[LanguageResponse]])
def list_languages(
    service: Annotated[CatalogService, Depends(get_catalog_service)],
) -> SuccessResponse[list[LanguageResponse]]:
    return SuccessResponse(data=service.list_languages())


@router.get("/pairs", response_model=SuccessResponse[list[LanguagePairResponse]])
def list_language_pairs(
    service: Annotated[CatalogService, Depends(get_catalog_service)],
) -> SuccessResponse[list[LanguagePairResponse]]:
    return SuccessResponse(data=service.list_language_pairs())
