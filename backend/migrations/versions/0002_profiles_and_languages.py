"""Add languages, profiles, and learning profiles.

Revision ID: 0002_profiles_and_languages
Revises: 0001_phase1_foundation
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_profiles_and_languages"
down_revision: str | Sequence[str] | None = "0001_phase1_foundation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ENGLISH_ID = "11111111-1111-4111-8111-111111111111"
FRENCH_ID = "22222222-2222-4222-8222-222222222222"
GERMAN_ID = "33333333-3333-4333-8333-333333333333"


def upgrade() -> None:
    op.create_table(
        "languages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("native_name", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("code", name="uq_languages_code"),
    )
    op.create_table(
        "profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("display_name", sa.String(length=80), nullable=True),
        sa.Column("timezone", sa.String(length=64), nullable=False, server_default="UTC"),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "learning_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("profiles.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "explanation_language_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("languages.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "target_language_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("languages.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("level", sa.String(length=10), nullable=False, server_default="A1"),
        sa.Column("daily_goal_minutes", sa.SmallInteger(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("user_id", name="uq_learning_profiles_user_id"),
        sa.CheckConstraint(
            "explanation_language_id <> target_language_id",
            name="ck_learning_profiles_distinct_languages",
        ),
        sa.CheckConstraint("daily_goal_minutes IN (5, 10)", name="ck_learning_profiles_daily_goal"),
        sa.CheckConstraint("level = 'A1'", name="ck_learning_profiles_level_a1"),
    )
    op.execute(
        f"""
        INSERT INTO languages (id, code, name, native_name, is_active)
        VALUES
          ('{ENGLISH_ID}', 'en', 'English', 'English', true),
          ('{FRENCH_ID}', 'fr', 'French', 'Français', true),
          ('{GERMAN_ID}', 'de', 'German', 'Deutsch', true)
        """
    )
    op.execute("ALTER TABLE languages ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE profiles ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE learning_profiles ENABLE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY languages_public_read ON languages
        FOR SELECT
        USING (is_active = true)
        """
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS languages_public_read ON languages")
    op.drop_table("learning_profiles")
    op.drop_table("profiles")
    op.drop_table("languages")
