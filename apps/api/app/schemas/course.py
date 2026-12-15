from pydantic import BaseModel


class SchoolOut(BaseModel):
    id: int
    name: str


class CourseOut(BaseModel):
    id: int
    name: str
    code: str | None = None
    credit: float | None = None
    school_id: int


class ChapterOut(BaseModel):
    id: int
    course_id: int
    title: str
    order: int
    guide_md: str | None = None


class KnowledgePointOut(BaseModel):
    id: int
    chapter_id: int
    title: str
    card_md: str | None = None
    importance: float = 0.0
    difficulty: float = 0.0


class TechniqueOut(BaseModel):
    id: int
    kp_id: int
    name: str
    scenario: str | None = None
    steps_md: str | None = None
    motto: str | None = None
    counterexample_md: str | None = None


class GenerateCardRequest(BaseModel):
    """AI 生成知识点卡片。"""
    kp_id: int
