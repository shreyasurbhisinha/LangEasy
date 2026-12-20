"""Add progress tables used by the dashboard.

Revision ID: 0004_dashboard_progress
Revises: 0003_courses_and_lessons
Create Date: 2026-12-20
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004_dashboard_progress"
down_revision: Union[str, Sequence[str], None] = "0003_courses_and_lessons"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_lesson_progress",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="not_started"),
        sa.Column("current_step", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("user_id", "lesson_id", name="uq_user_lesson_progress_user_lesson"),
        sa.CheckConstraint(
            "status IN ('not_started', 'in_progress', 'completed')",
            name="ck_user_lesson_progress_status",
        ),
        sa.CheckConstraint("current_step >= 0", name="ck_user_lesson_progress_step"),
    )
    op.create_table(
        "flashcard_review_states",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "vocabulary_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("vocabulary.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("repetitions", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("interval_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("ease_factor", sa.Numeric(4, 2), nullable=False, server_default="2.50"),
        sa.Column("next_review_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "user_id",
            "vocabulary_id",
            name="uq_flashcard_review_states_user_vocab",
        ),
        sa.CheckConstraint("repetitions >= 0", name="ck_flashcard_review_states_repetitions"),
        sa.CheckConstraint("interval_days >= 0", name="ck_flashcard_review_states_interval"),
        sa.CheckConstraint("ease_factor >= 1.30", name="ck_flashcard_review_states_ease"),
    )
    op.create_table(
        "daily_activity",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("activity_date", sa.Date(), nullable=False),
        sa.Column("minutes_spent", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("lessons_completed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("words_reviewed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("xp_earned", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("user_id", "activity_date", name="uq_daily_activity_user_date"),
        sa.CheckConstraint("minutes_spent >= 0", name="ck_daily_activity_minutes"),
        sa.CheckConstraint("lessons_completed >= 0", name="ck_daily_activity_lessons"),
        sa.CheckConstraint("words_reviewed >= 0", name="ck_daily_activity_words"),
        sa.CheckConstraint("xp_earned >= 0", name="ck_daily_activity_xp"),
    )
    op.create_index(
        "ix_user_lesson_progress_user_status",
        "user_lesson_progress",
        ["user_id", "status"],
    )
    op.create_index("ix_user_lesson_progress_lesson_id", "user_lesson_progress", ["lesson_id"])
    op.create_index(
        "ix_flashcard_review_states_user_due",
        "flashcard_review_states",
        ["user_id", "next_review_at"],
    )
    op.create_index(
        "ix_flashcard_review_states_vocabulary_id",
        "flashcard_review_states",
        ["vocabulary_id"],
    )
    op.create_index(
        "ix_daily_activity_user_date",
        "daily_activity",
        ["user_id", "activity_date"],
    )

    for table in ("user_lesson_progress", "flashcard_review_states", "daily_activity"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.drop_table("daily_activity")
    op.drop_table("flashcard_review_states")
    op.drop_table("user_lesson_progress")
