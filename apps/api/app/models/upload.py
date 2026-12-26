"""拍照/上传错题记录。"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base


class MistakeUpload(Base):
    """一次拍照或图片上传录入。"""
    __tablename__ = "mistake_upload"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int | None] = mapped_column(ForeignKey("question.id"), nullable=True)
    image_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    subject: Mapped[str] = mapped_column(String(64), default="高等数学")
    my_answer: Mapped[str] = mapped_column(Text, default="")
    ai_root_cause: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_solution: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
