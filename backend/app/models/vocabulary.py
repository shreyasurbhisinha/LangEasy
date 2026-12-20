import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Vocabulary(Base):
    __tablename__ = "vocabulary"
    __table_args__ = (
        UniqueConstraint(
            "language_id",
            "word",
            "part_of_speech",
            name="uq_vocabulary_language_word_pos",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    language_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("languages.id", ondelete="RESTRICT"), nullable=False
    )
    word: Mapped[str] = mapped_column(String(80), nullable=False)
    pronunciation: Mapped[str | None] = mapped_column(String(80), nullable=True)
    phonetic_text: Mapped[str | None] = mapped_column(String(80), nullable=True)
    part_of_speech: Mapped[str | None] = mapped_column(String(40), nullable=True)
    audio_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class VocabularyTranslation(Base):
    __tablename__ = "vocabulary_translations"
    __table_args__ = (
        UniqueConstraint(
            "vocabulary_id",
            "explanation_language_id",
            name="uq_vocabulary_translations_pair",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vocabulary_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vocabulary.id", ondelete="RESTRICT"), nullable=False
    )
    explanation_language_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("languages.id", ondelete="RESTRICT"), nullable=False
    )
    translation: Mapped[str] = mapped_column(String(120), nullable=False)
    example_sentence: Mapped[str | None] = mapped_column(Text, nullable=True)
    example_translation: Mapped[str | None] = mapped_column(Text, nullable=True)
