from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import get_current_user_id
from app.core.database import get_db
from app.schemas.common import SuccessResponse
from app.schemas.profile import (
    LearningProfileResponse,
    LearningProfileUpdateRequest,
    ProfileResponse,
    ProfileUpdateRequest,
)
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/api/v1/users", tags=["users"])


def get_profile_service(session: Annotated[Session, Depends(get_db)]) -> ProfileService:
    return ProfileService(session)


@router.get("/me", response_model=SuccessResponse[ProfileResponse])
def read_me(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProfileService, Depends(get_profile_service)],
) -> SuccessResponse[ProfileResponse]:
    return SuccessResponse(data=service.get_or_create_profile(user_id))


@router.patch("/me", response_model=SuccessResponse[ProfileResponse])
def update_me(
    payload: ProfileUpdateRequest,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProfileService, Depends(get_profile_service)],
) -> SuccessResponse[ProfileResponse]:
    return SuccessResponse(data=service.update_profile(user_id, payload))


@router.get("/me/learning-profile", response_model=SuccessResponse[LearningProfileResponse])
def read_learning_profile(
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProfileService, Depends(get_profile_service)],
) -> SuccessResponse[LearningProfileResponse]:
    return SuccessResponse(data=service.get_learning_profile(user_id))


@router.put("/me/learning-profile", response_model=SuccessResponse[LearningProfileResponse])
def update_learning_profile(
    payload: LearningProfileUpdateRequest,
    user_id: Annotated[UUID, Depends(get_current_user_id)],
    service: Annotated[ProfileService, Depends(get_profile_service)],
) -> SuccessResponse[LearningProfileResponse]:
    return SuccessResponse(data=service.upsert_learning_profile(user_id, payload))
