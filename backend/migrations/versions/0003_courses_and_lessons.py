"""Add courses, lessons, vocabulary, and the reviewed A1 library.

Revision ID: 0003_courses_and_lessons
Revises: 0002_profiles_and_languages
Create Date: 2026-12-20
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.seed.a1_library import (
    CONCEPTS,
    HIDDEN_LESSON_ID,
    LANGUAGE_IDS,
    LANGUAGE_NAMES,
    PAIRS,
    TOPICS,
    UNPUBLISHED_COURSE_ID,
    UNPUBLISHED_LESSON_ID,
    build_lesson_content,
    concepts_for_topic,
    course_id,
    example_sentence,
    lesson_id,
    stable_id,
    vocabulary_id,
)

revision: str = "0003_courses_and_lessons"
down_revision: str | Sequence[str] | None = "0002_profiles_and_languages"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "courses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(length=120), nullable=False),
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
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint(
            "explanation_language_id",
            "target_language_id",
            "level",
            "sequence_number",
            name="uq_courses_pair_level_sequence",
        ),
        sa.CheckConstraint(
            "explanation_language_id <> target_language_id",
            name="ck_courses_distinct_languages",
        ),
        sa.CheckConstraint("sequence_number > 0", name="ck_courses_sequence_positive"),
    )
    op.create_table(
        "lessons",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "course_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("courses.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("content", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("estimated_minutes", sa.SmallInteger(), nullable=False),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("course_id", "sequence_number", name="uq_lessons_course_sequence"),
        sa.CheckConstraint("sequence_number > 0", name="ck_lessons_sequence_positive"),
        sa.CheckConstraint(
            "estimated_minutes BETWEEN 1 AND 30",
            name="ck_lessons_estimated_minutes",
        ),
    )
    op.create_table(
        "vocabulary",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "language_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("languages.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("word", sa.String(length=80), nullable=False),
        sa.Column("pronunciation", sa.String(length=80), nullable=True),
        sa.Column("phonetic_text", sa.String(length=80), nullable=True),
        sa.Column("part_of_speech", sa.String(length=40), nullable=True),
        sa.Column("audio_url", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint(
            "language_id",
            "word",
            "part_of_speech",
            name="uq_vocabulary_language_word_pos",
        ),
    )
    op.create_table(
        "vocabulary_translations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "vocabulary_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("vocabulary.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "explanation_language_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("languages.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("translation", sa.String(length=120), nullable=False),
        sa.Column("example_sentence", sa.Text(), nullable=True),
        sa.Column("example_translation", sa.Text(), nullable=True),
        sa.UniqueConstraint(
            "vocabulary_id",
            "explanation_language_id",
            name="uq_vocabulary_translations_pair",
        ),
    )
    op.create_table(
        "lesson_vocabulary",
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="RESTRICT"),
            primary_key=True,
        ),
        sa.Column(
            "vocabulary_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("vocabulary.id", ondelete="RESTRICT"),
            primary_key=True,
        ),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.UniqueConstraint("lesson_id", "sequence_number", name="uq_lesson_vocabulary_sequence"),
    )

    op.create_index(
        "ix_courses_pair_published",
        "courses",
        ["explanation_language_id", "target_language_id", "level", "is_published"],
    )
    op.create_index("ix_courses_explanation_language_id", "courses", ["explanation_language_id"])
    op.create_index("ix_courses_target_language_id", "courses", ["target_language_id"])
    op.create_index(
        "ix_lessons_course_published_sequence",
        "lessons",
        ["course_id", "is_published", "sequence_number"],
    )
    op.create_index("ix_vocabulary_language_word", "vocabulary", ["language_id", "word"])
    op.create_index(
        "ix_vocabulary_translations_vocabulary_id",
        "vocabulary_translations",
        ["vocabulary_id"],
    )
    op.create_index(
        "ix_vocabulary_translations_explanation_language_id",
        "vocabulary_translations",
        ["explanation_language_id"],
    )
    op.create_index("ix_lesson_vocabulary_vocabulary_id", "lesson_vocabulary", ["vocabulary_id"])

    _seed_library()

    for table in (
        "courses",
        "lessons",
        "vocabulary",
        "vocabulary_translations",
        "lesson_vocabulary",
    ):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")

    op.execute(
        "CREATE POLICY courses_published_read ON courses FOR SELECT USING (is_published = true)"
    )
    op.execute(
        "CREATE POLICY lessons_published_read ON lessons FOR SELECT USING (is_published = true)"
    )
    op.execute("CREATE POLICY vocabulary_public_read ON vocabulary FOR SELECT USING (true)")
    op.execute(
        "CREATE POLICY vocabulary_translations_public_read ON vocabulary_translations FOR SELECT USING (true)"
    )
    op.execute(
        "CREATE POLICY lesson_vocabulary_public_read ON lesson_vocabulary FOR SELECT USING (true)"
    )


def _seed_library() -> None:
    connection = op.get_bind()
    vocabulary_rows: list[dict[str, object]] = []
    translation_rows: list[dict[str, object]] = []
    seen_vocab: set[tuple[str, str, str]] = set()

    for concept in CONCEPTS:
        for language_code in LANGUAGE_IDS:
            word = str(concept[language_code])
            pos = str(concept["pos"])
            key = (language_code, word, pos)
            if key in seen_vocab:
                continue
            seen_vocab.add(key)
            vocab_id = vocabulary_id(language_code, word, pos)
            vocabulary_rows.append(
                {
                    "id": vocab_id,
                    "language_id": LANGUAGE_IDS[language_code],
                    "word": word,
                    "pronunciation": word,
                    "phonetic_text": word,
                    "part_of_speech": pos,
                    "audio_url": None,
                }
            )
            for explanation_code in LANGUAGE_IDS:
                if explanation_code == language_code:
                    continue
                translation_rows.append(
                    {
                        "id": stable_id(
                            f"translation:{language_code}:{word}:{pos}:{explanation_code}"
                        ),
                        "vocabulary_id": vocab_id,
                        "explanation_language_id": LANGUAGE_IDS[explanation_code],
                        "translation": str(concept[explanation_code]),
                        "example_sentence": example_sentence(language_code, word),
                        "example_translation": example_sentence(
                            explanation_code, str(concept[explanation_code])
                        ),
                    }
                )

    connection.execute(
        sa.text(
            """
            INSERT INTO vocabulary (
              id, language_id, word, pronunciation, phonetic_text, part_of_speech, audio_url
            ) VALUES (
              :id, :language_id, :word, :pronunciation, :phonetic_text, :part_of_speech, :audio_url
            )
            """
        ),
        vocabulary_rows,
    )
    connection.execute(
        sa.text(
            """
            INSERT INTO vocabulary_translations (
              id, vocabulary_id, explanation_language_id, translation, example_sentence, example_translation
            ) VALUES (
              :id, :vocabulary_id, :explanation_language_id, :translation, :example_sentence, :example_translation
            )
            """
        ),
        translation_rows,
    )

    course_rows: list[dict[str, object]] = []
    lesson_rows: list[dict[str, object]] = []
    lesson_vocab_rows: list[dict[str, object]] = []

    for explanation, target in PAIRS:
        published_course_id = course_id(explanation, target)
        course_rows.append(
            {
                "id": published_course_id,
                "title": f"{LANGUAGE_NAMES[explanation]} to {LANGUAGE_NAMES[target]} A1",
                "explanation_language_id": LANGUAGE_IDS[explanation],
                "target_language_id": LANGUAGE_IDS[target],
                "level": "A1",
                "sequence_number": 1,
                "is_published": True,
            }
        )
        for index, topic in enumerate(TOPICS, start=1):
            vocab_ids: list[str] = []
            for concept in concepts_for_topic(topic):
                word = str(concept[target])
                pos = str(concept["pos"])
                vocab_ids.append(str(vocabulary_id(target, word, pos)))
            current_lesson_id = lesson_id(explanation, target, index)
            lesson_rows.append(
                {
                    "id": current_lesson_id,
                    "course_id": published_course_id,
                    "title": build_lesson_content(explanation, topic, vocab_ids)["steps"][0][
                        "title"
                    ],
                    "content": build_lesson_content(explanation, topic, vocab_ids),
                    "estimated_minutes": 5,
                    "sequence_number": index,
                    "is_published": True,
                }
            )
            for vocab_index, vocab_id in enumerate(vocab_ids, start=1):
                lesson_vocab_rows.append(
                    {
                        "lesson_id": current_lesson_id,
                        "vocabulary_id": vocab_id,
                        "sequence_number": vocab_index,
                    }
                )

        if explanation == "en" and target == "fr":
            hidden_topic = TOPICS[0]
            hidden_vocab_ids = [
                str(vocabulary_id(target, str(concept[target]), str(concept["pos"])))
                for concept in concepts_for_topic(hidden_topic)
            ]
            lesson_rows.append(
                {
                    "id": HIDDEN_LESSON_ID,
                    "course_id": published_course_id,
                    "title": "Hidden draft lesson",
                    "content": build_lesson_content(explanation, hidden_topic, hidden_vocab_ids),
                    "estimated_minutes": 5,
                    "sequence_number": 99,
                    "is_published": False,
                }
            )

    course_rows.append(
        {
            "id": UNPUBLISHED_COURSE_ID,
            "title": "Draft English to French A1",
            "explanation_language_id": LANGUAGE_IDS["en"],
            "target_language_id": LANGUAGE_IDS["fr"],
            "level": "A1",
            "sequence_number": 2,
            "is_published": False,
        }
    )
    draft_vocab_ids = [
        str(vocabulary_id("fr", str(concept["fr"]), str(concept["pos"])))
        for concept in concepts_for_topic("greetings")
    ]
    lesson_rows.append(
        {
            "id": UNPUBLISHED_LESSON_ID,
            "course_id": UNPUBLISHED_COURSE_ID,
            "title": "Draft greetings",
            "content": build_lesson_content("en", "greetings", draft_vocab_ids),
            "estimated_minutes": 5,
            "sequence_number": 1,
            "is_published": True,
        }
    )

    connection.execute(
        sa.text(
            """
            INSERT INTO courses (
              id, title, explanation_language_id, target_language_id, level, sequence_number, is_published
            ) VALUES (
              :id, :title, :explanation_language_id, :target_language_id, :level, :sequence_number, :is_published
            )
            """
        ),
        course_rows,
    )
    connection.execute(
        sa.text(
            """
            INSERT INTO lessons (
              id, course_id, title, content, estimated_minutes, sequence_number, is_published
            ) VALUES (
              :id, :course_id, :title, CAST(:content AS jsonb), :estimated_minutes, :sequence_number, :is_published
            )
            """
        ),
        [
            {
                **row,
                "content": __import__("json").dumps(row["content"]),
            }
            for row in lesson_rows
        ],
    )
    connection.execute(
        sa.text(
            """
            INSERT INTO lesson_vocabulary (lesson_id, vocabulary_id, sequence_number)
            VALUES (:lesson_id, :vocabulary_id, :sequence_number)
            """
        ),
        lesson_vocab_rows,
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS lesson_vocabulary_public_read ON lesson_vocabulary")
    op.execute(
        "DROP POLICY IF EXISTS vocabulary_translations_public_read ON vocabulary_translations"
    )
    op.execute("DROP POLICY IF EXISTS vocabulary_public_read ON vocabulary")
    op.execute("DROP POLICY IF EXISTS lessons_published_read ON lessons")
    op.execute("DROP POLICY IF EXISTS courses_published_read ON courses")
    op.drop_table("lesson_vocabulary")
    op.drop_table("vocabulary_translations")
    op.drop_table("vocabulary")
    op.drop_table("lessons")
    op.drop_table("courses")
