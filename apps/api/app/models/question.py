"""真题与题目（含 AI 生成的模拟题）。"""
from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base
from .compat import JSONType  # 兼容 SQLite/PG


class PastExam(Base):
    """一份原卷。"""
    __tablename__ = "past_exam"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("course.id"))
    year: Mapped[int] = mapped_column(Integer)
    term: Mapped[str | None] = mapped_column(String(32), nullable=True)
    source: Mapped[str | None] = mapped_column(String(128), nullable=True)
    file_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    questions: Mapped[list["Question"]] = relationship(back_populates="exam")


class Question(Base):
    """题目：真题或 AI 生成的模拟题。"""
    __tablename__ = "question"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exam_id: Mapped[int | None] = mapped_column(ForeignKey("past_exam.id"), nullable=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("course.id"))
    kp_ids: Mapped[list] = mapped_column(JSONType, default=list)  # 关联知识点 id 列表
    type: Mapped[str] = mapped_column(String(32))  # choice/fill/short_answer/proof
    stem: Mapped[str] = mapped_column(Text)
    options: Mapped[dict | None] = mapped_column(JSONType, nullable=True)
    answer: Mapped[str] = mapped_column(Text)
    solution_md: Mapped[str | None] = mapped_column(Text, nullable=True)
    score: Mapped[float] = mapped_column(Float, default=1.0)
    difficulty: Mapped[float] = mapped_column(Float, default=3.0)  # 1~5
    source_type: Mapped[str] = mapped_column(String(32), default="official")  # official/upload/ai_generated
    exam: Mapped["PastExam | None"] = relationship(back_populates="questions")
