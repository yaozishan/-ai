from pydantic import BaseModel


class QuestionOut(BaseModel):
    id: int
    course_id: int
    kp_ids: list[int] = []
    type: str
    stem: str
    options: dict | None = None
    answer: str
    solution_md: str | None = None
    score: float = 1.0
    difficulty: float = 3.0
    source_type: str = "official"


class GenerateRequest(BaseModel):
    """AI 出题请求。"""
    course_id: int
    kp_ids: list[int]
    difficulty: float = 3.0  # 1~5
    type: str = "short_answer"  # choice/fill/short_answer/proof
    count: int = 1
