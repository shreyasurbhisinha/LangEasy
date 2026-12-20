from uuid import UUID

from pydantic import BaseModel, Field


class LanguageResponse(BaseModel):
    code: str
    name: str
    native_name: str


class LanguagePairResponse(BaseModel):
    explanation_language_code: str
    target_language_code: str
    published_course_count: int


class CourseSummaryResponse(BaseModel):
    id: UUID
    title: str
    explanation_language_code: str
    target_language_code: str
    level: str
    sequence_number: int
    lesson_count: int


class LessonSummaryResponse(BaseModel):
    id: UUID
    title: str
    sequence_number: int
    estimated_minutes: int


class CourseDetailResponse(CourseSummaryResponse):
    lessons: list[LessonSummaryResponse]


class VocabularySummaryResponse(BaseModel):
    id: UUID
    word: str
    pronunciation: str | None
    phonetic_text: str | None
    part_of_speech: str | None
    audio_url: str | None
    translation: str
    example_sentence: str | None
    example_translation: str | None


class LessonDetailResponse(BaseModel):
    id: UUID
    course_id: UUID
    title: str
    estimated_minutes: int
    sequence_number: int
    content: dict[str, object]
    vocabulary: list[VocabularySummaryResponse]


class PaginatedCourses(BaseModel):
    items: list[CourseSummaryResponse]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class PaginatedVocabulary(BaseModel):
    items: list[VocabularySummaryResponse]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class CourseListQuery(BaseModel):
    target_language: str | None = None
    explanation_language: str | None = None
    level: str | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=50)
