from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.language import Language
from app.models.learning_profile import LearningProfile
from app.models.profile import Profile


class ProfileRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_profile(self, user_id: UUID) -> Profile | None:
        return self.session.get(Profile, user_id)

    def add_profile(self, profile: Profile) -> Profile:
        self.session.add(profile)
        self.session.flush()
        return profile

    def get_language_by_code(self, code: str) -> Language | None:
        statement = select(Language).where(Language.code == code, Language.is_active.is_(True))
        return self.session.scalar(statement)

    def get_learning_profile(self, user_id: UUID) -> LearningProfile | None:
        statement = select(LearningProfile).where(LearningProfile.user_id == user_id)
        return self.session.scalar(statement)

    def add_learning_profile(self, learning_profile: LearningProfile) -> LearningProfile:
        self.session.add(learning_profile)
        self.session.flush()
        return learning_profile
