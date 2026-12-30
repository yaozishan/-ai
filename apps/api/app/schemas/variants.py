"""举一反三 / 相似题推荐。"""
from pydantic import BaseModel, Field


class VariantRequest(BaseModel):
    question_id: int
    count: int = Field(default=2, ge=1, le=3)
    difficulty: float | None = None


class VariantOut(BaseModel):
    id: int
    course_id: int = 1
    stem: str
    options: dict | None = None
    answer: str
    solution_md: str | None = None
    difficulty: float = 3.0
    source_type: str = "similar"
    kp_ids: list[int] = []


class VariantsResponse(BaseModel):
    mode: str  # ai | similar
    note: str
    base_question: str
    knowledge_point: str | None = None
    variants: list[VariantOut] = []
