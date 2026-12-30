from datetime import datetime

from pydantic import BaseModel


class AnswerRequest(BaseModel):
    question_id: int
    user_answer: str
    course_id: int = 1


class AnswerOut(BaseModel):
    id: int
    question_id: int
    user_answer: str
    is_correct: bool
    ai_feedback: str | None = None
    created_at: datetime


class MistakeOut(BaseModel):
    """错题（含题目信息）。"""
    answer_id: int
    question_id: int
    stem: str
    user_answer: str
    correct_answer: str
    error_type: str | None = None
    ai_root_cause: str | None = None
    kp_ids: list[int] = []
    created_at: datetime
