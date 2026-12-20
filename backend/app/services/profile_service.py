from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.language import Language
from app.models.learning_profile import LearningProfile
from app.models.profile import Profile
from app.repositories.profile_repository import ProfileRepository
from app.schemas.profile import (
    LearningProfileResponse,
    LearningProfileUpdateRequest,
    ProfileResponse,
    ProfileUpdateRequest,
)


class ProfileService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repository = ProfileRepository(session)

    def get_or_create_profile(self, user_id: UUID) -> ProfileResponse:
        profile = self.repository.get_profile(user_id)
        if profile is None:
            profile = self.repository.add_profile(Profile(id=user_id, timezone="UTC"))
            self.session.commit()
            self.session.refresh(profile)
        return ProfileResponse.model_validate(profile, from_attributes=True)

    def update_profile(self, user_id: UUID, payload: ProfileUpdateRequest) -> ProfileResponse:
        profile = self.repository.get_profile(user_id)
        if profile is None:
            profile = self.repository.add_profile(Profile(id=user_id, timezone="UTC"))

        if payload.display_name is not None:
            profile.display_name = payload.display_name.strip() or None
        if payload.timezone is not None:
            self._validate_timezone(payload.timezone)
            profile.timezone = payload.timezone

        self.session.commit()
        self.session.refresh(profile)
        return ProfileResponse.model_validate(profile, from_attributes=True)

    def get_learning_profile(self, user_id: UUID) -> LearningProfileResponse:
        self.get_or_create_profile(user_id)
        learning_profile = self.repository.get_learning_profile(user_id)
        if learning_profile is None:
            raise AppError(
                404,
                "LEARNING_PROFILE_REQUIRED",
                "Learning preferences have not been saved",
            )
        return self._to_learning_response(user_id, learning_profile)

    def upsert_learning_profile(
        self, user_id: UUID, payload: LearningProfileUpdateRequest
    ) -> LearningProfileResponse:
        if payload.explanation_language_code == payload.target_language_code:
            raise AppError(
                400,
                "VALIDATION_ERROR",
                "Explanation and target languages must be different",
            )
        if payload.level != "A1":
            raise AppError(400, "VALIDATION_ERROR", "Only A1 is supported in Phase 1")
        if payload.daily_goal_minutes not in (5, 10):
            raise AppError(400, "VALIDATION_ERROR", "Daily goal must be 5 or 10 minutes")
        self._validate_timezone(payload.timezone)

        explanation = self.repository.get_language_by_code(payload.explanation_language_code)
        target = self.repository.get_language_by_code(payload.target_language_code)
        if explanation is None or target is None:
            raise AppError(400, "VALIDATION_ERROR", "The supplied language pair is invalid")

        profile = self.repository.get_profile(user_id)
        if profile is None:
            profile = self.repository.add_profile(Profile(id=user_id, timezone=payload.timezone))
        else:
            profile.timezone = payload.timezone

        learning_profile = self.repository.get_learning_profile(user_id)
        if learning_profile is None:
            learning_profile = self.repository.add_learning_profile(
                LearningProfile(
                    user_id=user_id,
                    explanation_language_id=explanation.id,
                    target_language_id=target.id,
                    level=payload.level,
                    daily_goal_minutes=payload.daily_goal_minutes,
                )
            )
        else:
            learning_profile.explanation_language_id = explanation.id
            learning_profile.target_language_id = target.id
            learning_profile.level = payload.level
            learning_profile.daily_goal_minutes = payload.daily_goal_minutes
            learning_profile.is_active = True

        self.session.commit()
        self.session.refresh(learning_profile)
        return self._to_learning_response(user_id, learning_profile)

    def _to_learning_response(
        self, user_id: UUID, learning_profile: LearningProfile
    ) -> LearningProfileResponse:
        profile = self.repository.get_profile(user_id)
        explanation = self.session.get(Language, learning_profile.explanation_language_id)
        target = self.session.get(Language, learning_profile.target_language_id)
        if profile is None or explanation is None or target is None:
            raise AppError(500, "INTERNAL_ERROR", "An unexpected error occurred")
        return LearningProfileResponse(
            explanation_language_code=explanation.code,
            target_language_code=target.code,
            level=learning_profile.level,
            daily_goal_minutes=learning_profile.daily_goal_minutes,
            timezone=profile.timezone,
            is_active=learning_profile.is_active,
        )

    @staticmethod
    def _validate_timezone(timezone: str) -> None:
        try:
            ZoneInfo(timezone)
        except ZoneInfoNotFoundError as exc:
            raise AppError(400, "VALIDATION_ERROR", "The supplied timezone is invalid") from exc
