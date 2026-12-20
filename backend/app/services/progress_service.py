from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.lesson import Lesson, LessonVocabulary
from app.models.progress import DailyActivity, FlashcardReviewState, UserLessonProgress
from app.models.rewards import Achievement, RewardEvent, UserAchievement
from app.repositories.catalog_repository import CatalogRepository
from app.repositories.profile_repository import ProfileRepository
from app.schemas.progress import LessonCompleteResponse, LessonProgressResponse
from app.services.dashboard_service import DashboardService
from app.services.profile_service import ProfileService

LESSON_COMPLETE_XP = 20


class ProgressService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.catalog = CatalogRepository(session)
        self.profiles = ProfileRepository(session)
        self.profile_service = ProfileService(session)

    def get_progress(self, user_id: UUID, lesson_id: UUID) -> LessonProgressResponse:
        self._require_published_lesson(lesson_id)
        self.profile_service.get_or_create_profile(user_id)
        progress = self._get_progress(user_id, lesson_id)
        if progress is None:
            return LessonProgressResponse(
                lesson_id=lesson_id,
                status="not_started",
                current_step=0,
                completed_at=None,
            )
        return self._to_progress(progress)

    def update_progress(
        self, user_id: UUID, lesson_id: UUID, current_step: int
    ) -> LessonProgressResponse:
        lesson = self._require_published_lesson(lesson_id)
        self.profile_service.get_or_create_profile(user_id)
        steps = lesson.content.get("steps", [])
        if not isinstance(steps, list) or current_step >= len(steps):
            raise AppError(400, "VALIDATION_ERROR", "The supplied data is invalid")

        progress = self._get_progress(user_id, lesson_id)
        if progress is None:
            if current_step > 1:
                raise AppError(400, "VALIDATION_ERROR", "Lesson steps cannot be skipped")
            progress = UserLessonProgress(
                id=uuid4(),
                user_id=user_id,
                lesson_id=lesson_id,
                status="in_progress",
                current_step=current_step,
            )
            self.session.add(progress)
        else:
            if progress.status != "completed" and current_step > progress.current_step + 1:
                raise AppError(400, "VALIDATION_ERROR", "Lesson steps cannot be skipped")
            if progress.status != "completed":
                progress.current_step = current_step
                progress.status = "in_progress"
        self.session.commit()
        self.session.refresh(progress)
        return self._to_progress(progress)

    def complete_lesson(self, user_id: UUID, lesson_id: UUID) -> LessonCompleteResponse:
        lesson = self._require_published_lesson(lesson_id)
        profile = self.profile_service.get_or_create_profile(user_id)
        learning_profile = self.profiles.get_learning_profile(user_id)
        if learning_profile is None:
            raise AppError(
                409,
                "LEARNING_PROFILE_REQUIRED",
                "Learning preferences have not been saved",
            )

        steps = lesson.content.get("steps", [])
        last_step = len(steps) - 1 if isinstance(steps, list) and steps else -1
        progress = self._get_progress(user_id, lesson_id)
        if progress is None or progress.current_step < last_step:
            raise AppError(409, "CONFLICT", "Finish every lesson step before completing")

        already_completed = progress.status == "completed"
        xp_awarded = 0
        if not already_completed:
            progress.status = "completed"
            progress.completed_at = datetime.now(UTC)
            xp_awarded = self._award_lesson_xp(user_id, lesson_id)
            self._create_flashcards(user_id, lesson_id)
            self._record_daily_activity(
                user_id,
                profile.timezone,
                lesson.estimated_minutes,
                xp_awarded,
            )
            self.session.flush()
            self._evaluate_achievements(user_id, learning_profile.daily_goal_minutes)
            self.session.commit()
            self.session.refresh(progress)

        return LessonCompleteResponse(
            lesson_id=lesson_id,
            status=progress.status,
            current_step=progress.current_step,
            completed_at=progress.completed_at,
            xp_awarded=xp_awarded,
            already_completed=already_completed,
        )

    def _require_published_lesson(self, lesson_id: UUID) -> Lesson:
        lesson = self.catalog.get_lesson(lesson_id)
        if lesson is None or not lesson.is_published:
            raise AppError(404, "NOT_FOUND", "The requested lesson was not found")
        course = self.catalog.get_course(lesson.course_id)
        if course is None or not course.is_published:
            raise AppError(404, "NOT_FOUND", "The requested lesson was not found")
        return lesson

    def _get_progress(self, user_id: UUID, lesson_id: UUID) -> UserLessonProgress | None:
        statement = select(UserLessonProgress).where(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.lesson_id == lesson_id,
        )
        return self.session.scalar(statement)

    def _award_lesson_xp(self, user_id: UUID, lesson_id: UUID) -> int:
        key = f"lesson_complete:{user_id}:{lesson_id}"
        existing = self.session.scalar(
            select(RewardEvent).where(RewardEvent.idempotency_key == key)
        )
        if existing is not None:
            return 0
        self.session.add(
            RewardEvent(
                id=uuid4(),
                user_id=user_id,
                event_type="lesson_complete",
                idempotency_key=key,
                xp_amount=LESSON_COMPLETE_XP,
            )
        )
        return LESSON_COMPLETE_XP

    def _create_flashcards(self, user_id: UUID, lesson_id: UUID) -> None:
        vocabulary_ids = list(
            self.session.scalars(
                select(LessonVocabulary.vocabulary_id).where(
                    LessonVocabulary.lesson_id == lesson_id
                )
            )
        )
        existing = set(
            self.session.scalars(
                select(FlashcardReviewState.vocabulary_id).where(
                    FlashcardReviewState.user_id == user_id,
                    FlashcardReviewState.vocabulary_id.in_(vocabulary_ids),
                )
            )
        )
        now = datetime.now(UTC)
        for vocabulary_id in vocabulary_ids:
            if vocabulary_id in existing:
                continue
            self.session.add(
                FlashcardReviewState(
                    id=uuid4(),
                    user_id=user_id,
                    vocabulary_id=vocabulary_id,
                    repetitions=0,
                    interval_days=0,
                    ease_factor=Decimal("2.50"),
                    next_review_at=now,
                )
            )

    def _record_daily_activity(
        self, user_id: UUID, timezone_name: str, minutes: int, xp_amount: int
    ) -> None:
        today = datetime.now(self._timezone(timezone_name)).date()
        row = self.session.scalar(
            select(DailyActivity).where(
                DailyActivity.user_id == user_id,
                DailyActivity.activity_date == today,
            )
        )
        if row is None:
            row = DailyActivity(
                id=uuid4(),
                user_id=user_id,
                activity_date=today,
                minutes_spent=0,
                lessons_completed=0,
                words_reviewed=0,
                xp_earned=0,
            )
            self.session.add(row)
        row.minutes_spent += minutes
        row.lessons_completed += 1
        row.xp_earned += xp_amount

    def _evaluate_achievements(self, user_id: UUID, daily_goal_minutes: int) -> None:
        completed = int(
            self.session.scalar(
                select(func.count())
                .select_from(UserLessonProgress)
                .where(
                    UserLessonProgress.user_id == user_id,
                    UserLessonProgress.status == "completed",
                )
            )
            or 0
        )
        dashboard = DashboardService(self.session).get_dashboard(user_id)
        words = dashboard.total_words_learned
        streak = dashboard.current_streak
        unlocks = {
            "first_lesson": completed >= 1,
            "streak_3": streak >= 3,
            "streak_7": streak >= 7,
            "words_25": words >= 25,
        }
        for code, earned in unlocks.items():
            if earned:
                self._unlock(user_id, code)

    def _unlock(self, user_id: UUID, code: str) -> None:
        achievement = self.session.scalar(
            select(Achievement).where(Achievement.code == code, Achievement.is_active.is_(True))
        )
        if achievement is None:
            return
        existing = self.session.scalar(
            select(UserAchievement).where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement.id,
            )
        )
        if existing is not None:
            return
        self.session.add(
            UserAchievement(id=uuid4(), user_id=user_id, achievement_id=achievement.id)
        )
        if achievement.xp_reward:
            key = f"achievement:{user_id}:{achievement.id}"
            reward = self.session.scalar(
                select(RewardEvent).where(RewardEvent.idempotency_key == key)
            )
            if reward is None:
                self.session.add(
                    RewardEvent(
                        id=uuid4(),
                        user_id=user_id,
                        event_type="achievement",
                        idempotency_key=key,
                        xp_amount=achievement.xp_reward,
                    )
                )

    @staticmethod
    def _to_progress(progress: UserLessonProgress) -> LessonProgressResponse:
        return LessonProgressResponse(
            lesson_id=progress.lesson_id,
            status=progress.status,
            current_step=progress.current_step,
            completed_at=progress.completed_at,
        )

    @staticmethod
    def _timezone(name: str) -> ZoneInfo:
        try:
            return ZoneInfo(name)
        except ZoneInfoNotFoundError:
            return ZoneInfo("UTC")
