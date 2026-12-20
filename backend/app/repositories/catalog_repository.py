from uuid import UUID

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, aliased

from app.models.course import Course
from app.models.language import Language
from app.models.lesson import Lesson, LessonVocabulary
from app.models.vocabulary import Vocabulary, VocabularyTranslation


class CatalogRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list_active_languages(self) -> list[Language]:
        statement = select(Language).where(Language.is_active.is_(True)).order_by(Language.code)
        return list(self.session.scalars(statement))

    def get_language_by_code(self, code: str) -> Language | None:
        statement = select(Language).where(Language.code == code, Language.is_active.is_(True))
        return self.session.scalar(statement)

    def published_course_count(self, explanation_id: UUID, target_id: UUID) -> int:
        statement = (
            select(func.count())
            .select_from(Course)
            .where(
                Course.explanation_language_id == explanation_id,
                Course.target_language_id == target_id,
                Course.is_published.is_(True),
            )
        )
        return int(self.session.scalar(statement) or 0)

    def list_published_courses(
        self,
        explanation_id: UUID | None,
        target_id: UUID | None,
        level: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[tuple[Course, Language, Language, int]], int]:
        explanation = aliased(Language)
        target = aliased(Language)
        lesson_count = (
            select(func.count())
            .where(Lesson.course_id == Course.id, Lesson.is_published.is_(True))
            .correlate(Course)
            .scalar_subquery()
        )
        filters = [Course.is_published.is_(True)]
        if explanation_id is not None:
            filters.append(Course.explanation_language_id == explanation_id)
        if target_id is not None:
            filters.append(Course.target_language_id == target_id)
        if level is not None:
            filters.append(Course.level == level)

        total = int(
            self.session.scalar(select(func.count()).select_from(Course).where(*filters)) or 0
        )
        statement: Select[tuple[Course, Language, Language, int]] = (
            select(Course, explanation, target, lesson_count)
            .join(explanation, Course.explanation_language_id == explanation.id)
            .join(target, Course.target_language_id == target.id)
            .where(*filters)
            .order_by(Course.sequence_number, Course.title)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.session.execute(statement).all()), total

    def get_published_course(self, course_id: UUID) -> tuple[Course, Language, Language] | None:
        explanation = aliased(Language)
        target = aliased(Language)
        statement = (
            select(Course, explanation, target)
            .join(explanation, Course.explanation_language_id == explanation.id)
            .join(target, Course.target_language_id == target.id)
            .where(Course.id == course_id, Course.is_published.is_(True))
        )
        return self.session.execute(statement).first()

    def list_published_lessons(self, course_id: UUID) -> list[Lesson]:
        statement = (
            select(Lesson)
            .where(Lesson.course_id == course_id, Lesson.is_published.is_(True))
            .order_by(Lesson.sequence_number)
        )
        return list(self.session.scalars(statement))

    def get_lesson(self, lesson_id: UUID) -> Lesson | None:
        return self.session.get(Lesson, lesson_id)

    def get_course(self, course_id: UUID) -> Course | None:
        return self.session.get(Course, course_id)

    def list_lesson_vocabulary(
        self, lesson_id: UUID, explanation_language_id: UUID
    ) -> list[tuple[Vocabulary, VocabularyTranslation]]:
        statement = (
            select(Vocabulary, VocabularyTranslation)
            .join(LessonVocabulary, LessonVocabulary.vocabulary_id == Vocabulary.id)
            .join(
                VocabularyTranslation,
                (VocabularyTranslation.vocabulary_id == Vocabulary.id)
                & (VocabularyTranslation.explanation_language_id == explanation_language_id),
            )
            .where(LessonVocabulary.lesson_id == lesson_id)
            .order_by(LessonVocabulary.sequence_number)
        )
        return list(self.session.execute(statement).all())

    def list_vocabulary(
        self,
        language_id: UUID,
        explanation_language_id: UUID,
        search: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[tuple[Vocabulary, VocabularyTranslation]], int]:
        filters = [Vocabulary.language_id == language_id]
        if search:
            filters.append(Vocabulary.word.ilike(f"%{search}%"))
        total = int(
            self.session.scalar(select(func.count()).select_from(Vocabulary).where(*filters)) or 0
        )
        statement = (
            select(Vocabulary, VocabularyTranslation)
            .join(
                VocabularyTranslation,
                (VocabularyTranslation.vocabulary_id == Vocabulary.id)
                & (VocabularyTranslation.explanation_language_id == explanation_language_id),
            )
            .where(*filters)
            .order_by(Vocabulary.word)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(self.session.execute(statement).all()), total

    def get_vocabulary(
        self, vocabulary_id: UUID, explanation_language_id: UUID
    ) -> tuple[Vocabulary, VocabularyTranslation] | None:
        statement = (
            select(Vocabulary, VocabularyTranslation)
            .join(
                VocabularyTranslation,
                (VocabularyTranslation.vocabulary_id == Vocabulary.id)
                & (VocabularyTranslation.explanation_language_id == explanation_language_id),
            )
            .where(Vocabulary.id == vocabulary_id)
        )
        return self.session.execute(statement).first()
