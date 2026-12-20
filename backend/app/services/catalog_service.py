from math import ceil
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models.language import Language
from app.models.learning_profile import LearningProfile
from app.repositories.catalog_repository import CatalogRepository
from app.repositories.profile_repository import ProfileRepository
from app.schemas.catalog import (
    CourseDetailResponse,
    CourseSummaryResponse,
    LanguagePairResponse,
    LanguageResponse,
    LessonDetailResponse,
    LessonSummaryResponse,
    PaginatedCourses,
    PaginatedVocabulary,
    VocabularySummaryResponse,
)


class CatalogService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.catalog = CatalogRepository(session)
        self.profiles = ProfileRepository(session)

    def list_languages(self) -> list[LanguageResponse]:
        return [
            LanguageResponse(
                code=language.code, name=language.name, native_name=language.native_name
            )
            for language in self.catalog.list_active_languages()
        ]

    def list_language_pairs(self) -> list[LanguagePairResponse]:
        languages = {language.code: language for language in self.catalog.list_active_languages()}
        pairs: list[LanguagePairResponse] = []
        for explanation in languages.values():
            for target in languages.values():
                if explanation.id == target.id:
                    continue
                pairs.append(
                    LanguagePairResponse(
                        explanation_language_code=explanation.code,
                        target_language_code=target.code,
                        published_course_count=self.catalog.published_course_count(
                            explanation.id, target.id
                        ),
                    )
                )
        return pairs

    def list_courses(
        self,
        user_id: UUID,
        explanation_language: str | None,
        target_language: str | None,
        level: str | None,
        page: int,
        page_size: int,
    ) -> PaginatedCourses:
        explanation_id, target_id = self._resolve_pair(
            user_id, explanation_language, target_language
        )
        rows, total = self.catalog.list_published_courses(
            explanation_id, target_id, level, page, page_size
        )
        items = [
            CourseSummaryResponse(
                id=course.id,
                title=course.title,
                explanation_language_code=explanation.code,
                target_language_code=target.code,
                level=course.level,
                sequence_number=course.sequence_number,
                lesson_count=int(lesson_count),
            )
            for course, explanation, target, lesson_count in rows
        ]
        return PaginatedCourses(
            items=items,
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=ceil(total / page_size) if total else 0,
        )

    def get_course(self, course_id: UUID) -> CourseDetailResponse:
        row = self.catalog.get_published_course(course_id)
        if row is None:
            raise AppError(404, "NOT_FOUND", "The requested course was not found")
        course, explanation, target = row
        lessons = self.catalog.list_published_lessons(course.id)
        return CourseDetailResponse(
            id=course.id,
            title=course.title,
            explanation_language_code=explanation.code,
            target_language_code=target.code,
            level=course.level,
            sequence_number=course.sequence_number,
            lesson_count=len(lessons),
            lessons=[
                LessonSummaryResponse(
                    id=lesson.id,
                    title=lesson.title,
                    sequence_number=lesson.sequence_number,
                    estimated_minutes=lesson.estimated_minutes,
                )
                for lesson in lessons
            ],
        )

    def get_lesson(self, lesson_id: UUID) -> LessonDetailResponse:
        lesson = self.catalog.get_lesson(lesson_id)
        if lesson is None or not lesson.is_published:
            raise AppError(404, "NOT_FOUND", "The requested lesson was not found")
        course = self.catalog.get_course(lesson.course_id)
        if course is None or not course.is_published:
            raise AppError(404, "NOT_FOUND", "The requested lesson was not found")
        vocabulary = [
            self._vocabulary_summary(item, translation)
            for item, translation in self.catalog.list_lesson_vocabulary(
                lesson.id, course.explanation_language_id
            )
        ]
        return LessonDetailResponse(
            id=lesson.id,
            course_id=lesson.course_id,
            title=lesson.title,
            estimated_minutes=lesson.estimated_minutes,
            sequence_number=lesson.sequence_number,
            content=lesson.content,
            vocabulary=vocabulary,
        )

    def list_vocabulary(
        self,
        user_id: UUID,
        language_code: str | None,
        explanation_language_code: str | None,
        search: str | None,
        page: int,
        page_size: int,
    ) -> PaginatedVocabulary:
        language, explanation = self._resolve_vocabulary_languages(
            user_id, language_code, explanation_language_code
        )
        rows, total = self.catalog.list_vocabulary(
            language.id, explanation.id, search, page, page_size
        )
        return PaginatedVocabulary(
            items=[self._vocabulary_summary(item, translation) for item, translation in rows],
            page=page,
            page_size=page_size,
            total_items=total,
            total_pages=ceil(total / page_size) if total else 0,
        )

    def get_vocabulary(
        self,
        user_id: UUID,
        vocabulary_id: UUID,
        explanation_language_code: str | None,
    ) -> VocabularySummaryResponse:
        _language, explanation = self._resolve_vocabulary_languages(
            user_id, None, explanation_language_code
        )
        row = self.catalog.get_vocabulary(vocabulary_id, explanation.id)
        if row is None:
            raise AppError(404, "NOT_FOUND", "The requested vocabulary item was not found")
        item, translation = row
        return self._vocabulary_summary(item, translation)

    def _resolve_pair(
        self,
        user_id: UUID,
        explanation_language: str | None,
        target_language: str | None,
    ) -> tuple[UUID | None, UUID | None]:
        if explanation_language is None and target_language is None:
            profile = self._require_learning_profile(user_id)
            return profile.explanation_language_id, profile.target_language_id

        explanation_id = None
        target_id = None
        if explanation_language is not None:
            explanation = self.catalog.get_language_by_code(explanation_language)
            if explanation is None:
                raise AppError(400, "VALIDATION_ERROR", "The supplied language pair is invalid")
            explanation_id = explanation.id
        if target_language is not None:
            target = self.catalog.get_language_by_code(target_language)
            if target is None:
                raise AppError(400, "VALIDATION_ERROR", "The supplied language pair is invalid")
            target_id = target.id
        if explanation_id is not None and explanation_id == target_id:
            raise AppError(400, "VALIDATION_ERROR", "The supplied language pair is invalid")
        return explanation_id, target_id

    def _resolve_vocabulary_languages(
        self,
        user_id: UUID,
        language_code: str | None,
        explanation_language_code: str | None,
    ):
        profile = self.profiles.get_learning_profile(user_id)
        language: Language | None = None
        explanation: Language | None = None
        if language_code:
            language = self.catalog.get_language_by_code(language_code)
        elif profile is not None:
            language = self.session.get(Language, profile.target_language_id)
        if explanation_language_code:
            explanation = self.catalog.get_language_by_code(explanation_language_code)
        elif profile is not None:
            explanation = self.session.get(Language, profile.explanation_language_id)
        if language is None or explanation is None or language.id == explanation.id:
            raise AppError(400, "VALIDATION_ERROR", "The supplied language pair is invalid")
        return language, explanation

    def _require_learning_profile(self, user_id: UUID) -> LearningProfile:
        profile = self.profiles.get_learning_profile(user_id)
        if profile is None:
            raise AppError(
                409, "LEARNING_PROFILE_REQUIRED", "Learning preferences have not been saved"
            )
        return profile

    @staticmethod
    def _vocabulary_summary(item, translation) -> VocabularySummaryResponse:
        return VocabularySummaryResponse(
            id=item.id,
            word=item.word,
            pronunciation=item.pronunciation,
            phonetic_text=item.phonetic_text,
            part_of_speech=item.part_of_speech,
            audio_url=item.audio_url,
            translation=translation.translation,
            example_sentence=translation.example_sentence,
            example_translation=translation.example_translation,
        )
