from datetime import UTC, datetime, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.lesson import LessonVocabulary
from app.models.progress import DailyActivity, FlashcardReviewState, UserLessonProgress
from app.repositories.profile_repository import ProfileRepository
from app.schemas.dashboard import DashboardResponse, WeeklyActivityItem
from app.services.profile_service import ProfileService
from app.services.streaks import current_streak, longest_streak, qualifying_dates


class DashboardService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.profiles = ProfileRepository(session)
        self.profile_service = ProfileService(session)

    def get_dashboard(self, user_id: UUID) -> DashboardResponse:
        profile = self.profile_service.get_or_create_profile(user_id)
        learning_profile = self.profiles.get_learning_profile(user_id)
        if learning_profile is None:
            raise AppError(
                409,
                "LEARNING_PROFILE_REQUIRED",
                "Learning preferences have not been saved",
            )

        timezone = self._timezone(profile.timezone)
        today = datetime.now(timezone).date()
        activity_rows = list(
            self.session.scalars(select(DailyActivity).where(DailyActivity.user_id == user_id))
        )
        activity = {
            row.activity_date: (row.minutes_spent, row.lessons_completed) for row in activity_rows
        }
        qualified = qualifying_dates(activity, learning_profile.daily_goal_minutes)
        today_row = next((row for row in activity_rows if row.activity_date == today), None)

        completed_lessons = int(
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
        completed_lesson_ids = select(UserLessonProgress.lesson_id).where(
            UserLessonProgress.user_id == user_id,
            UserLessonProgress.status == "completed",
        )
        total_words = int(
            self.session.scalar(
                select(func.count(func.distinct(LessonVocabulary.vocabulary_id))).where(
                    LessonVocabulary.lesson_id.in_(completed_lesson_ids)
                )
            )
            or 0
        )
        flashcards_due = int(
            self.session.scalar(
                select(func.count())
                .select_from(FlashcardReviewState)
                .where(
                    FlashcardReviewState.user_id == user_id,
                    FlashcardReviewState.next_review_at <= datetime.now(UTC),
                )
            )
            or 0
        )

        weekly_activity = []
        for offset in range(6, -1, -1):
            activity_date = today - timedelta(days=offset)
            row = next(
                (item for item in activity_rows if item.activity_date == activity_date),
                None,
            )
            weekly_activity.append(
                WeeklyActivityItem(
                    activity_date=activity_date,
                    minutes_spent=row.minutes_spent if row else 0,
                    lessons_completed=row.lessons_completed if row else 0,
                    xp_earned=row.xp_earned if row else 0,
                )
            )

        return DashboardResponse(
            greeting_name=profile.display_name or "Learner",
            daily_goal_minutes=learning_profile.daily_goal_minutes,
            minutes_today=today_row.minutes_spent if today_row else 0,
            current_streak=current_streak(qualified, today),
            longest_streak=longest_streak(qualified),
            total_words_learned=total_words,
            completed_lessons=completed_lessons,
            flashcards_due=flashcards_due,
            weekly_activity=weekly_activity,
        )

    @staticmethod
    def _timezone(name: str) -> ZoneInfo:
        try:
            return ZoneInfo(name)
        except ZoneInfoNotFoundError:
            return ZoneInfo("UTC")
