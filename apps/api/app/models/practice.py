"""练习与错题集。"""
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base
from .compat import JSONType


class PracticeSession(Base):
    """一次练习会话。"""
    __tablename__ = "practice_session"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, default=1)  # M1 单用户
    course_id: Mapped[int] = mapped_column(ForeignKey("course.id"))
    mode: Mapped[str] = mapped_column(String(32), default="single")  # single/exam
    started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class PracticeAnswer(Base):
    """一次作答记录（错题由此而来）。"""
    __tablename__ = "practice_answer"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("practice_session.id"))
    question_id: Mapped[int] = mapped_column(ForeignKey("question.id"))
    user_answer: Mapped[str] = mapped_column(Text)
    is_correct: Mapped[bool] = mapped_column(default=False)
    error_type: Mapped[str | None] = mapped_column(String(32), nullable=True)  # calc/concept/unknown/timeout
    ai_root_cause: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Mastery(Base):
    """知识点掌握度 1~3。"""
    __tablename__ = "mastery"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, default=1)
    kp_id: Mapped[int] = mapped_column(ForeignKey("knowledge_point.id"))
    level: Mapped[int] = mapped_column(Integer, default=1)  # 1不会 2半会 3会
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
