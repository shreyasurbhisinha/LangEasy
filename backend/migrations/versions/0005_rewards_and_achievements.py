"""Add reward events and achievements.

Revision ID: 0005_rewards_and_achievements
Revises: 0004_dashboard_progress
Create Date: 2026-12-20
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.seed.a1_library import stable_id

revision: str = "0005_rewards_and_achievements"
down_revision: Union[str, Sequence[str], None] = "0004_dashboard_progress"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ACHIEVEMENTS = (
    ("first_lesson", "First lesson", "Complete your first lesson", 10),
    ("streak_3", "Three-day streak", "Learn 3 days in a row", 15),
    ("streak_7", "Seven-day streak", "Learn 7 days in a row", 30),
    ("words_25", "25 words", "Learn 25 words", 15),
    ("quiz_first_pass", "First quiz pass", "Pass your first quiz", 10),
)


def upgrade() -> None:
    op.create_table(
        "reward_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(length=40), nullable=False),
        sa.Column("idempotency_key", sa.String(length=160), nullable=False),
        sa.Column("xp_amount", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("idempotency_key", name="uq_reward_events_idempotency_key"),
        sa.CheckConstraint("xp_amount >= 0", name="ck_reward_events_xp"),
    )
    op.create_table(
        "achievements",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("xp_reward", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.UniqueConstraint("code", name="uq_achievements_code"),
    )
    op.create_table(
        "user_achievements",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "achievement_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("achievements.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "unlocked_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "user_id",
            "achievement_id",
            name="uq_user_achievements_user_achievement",
        ),
    )
    op.create_index("ix_reward_events_user_created", "reward_events", ["user_id", "created_at"])
    op.create_index("ix_user_achievements_user_id", "user_achievements", ["user_id"])

    connection = op.get_bind()
    connection.execute(
        sa.text(
            """
            INSERT INTO achievements (id, code, name, description, xp_reward, is_active)
            VALUES (:id, :code, :name, :description, :xp_reward, true)
            """
        ),
        [
            {
                "id": stable_id(f"achievement:{code}"),
                "code": code,
                "name": name,
                "description": description,
                "xp_reward": xp_reward,
            }
            for code, name, description, xp_reward in ACHIEVEMENTS
        ],
    )

    for table in ("reward_events", "achievements", "user_achievements"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY achievements_public_read ON achievements FOR SELECT USING (is_active = true)"
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS achievements_public_read ON achievements")
    op.drop_table("user_achievements")
    op.drop_table("achievements")
    op.drop_table("reward_events")
