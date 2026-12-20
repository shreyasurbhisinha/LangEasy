from datetime import date

from pydantic import BaseModel


class WeeklyActivityItem(BaseModel):
    activity_date: date
    minutes_spent: int
    lessons_completed: int
    xp_earned: int


class DashboardResponse(BaseModel):
    greeting_name: str
    daily_goal_minutes: int
    minutes_today: int
    current_streak: int
    longest_streak: int
    total_words_learned: int
    completed_lessons: int
    flashcards_due: int
    weekly_activity: list[WeeklyActivityItem]
