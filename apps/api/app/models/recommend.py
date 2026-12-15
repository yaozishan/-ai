"""B 站推荐课程资源。"""
from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..database import Base
from .compat import JSONType


class BilibiliResource(Base):
    __tablename__ = "bilibili_resource"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bvid: Mapped[str] = mapped_column(String(32), index=True)
    title: Mapped[str] = mapped_column(String(256))
    up_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    up_mid: Mapped[str | None] = mapped_column(String(32), nullable=True)
    duration: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 秒
    cover_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    kp_ids: Mapped[list] = mapped_column(JSONType, default=list)
    course_id: Mapped[int | None] = mapped_column(ForeignKey("course.id"), nullable=True)
    level: Mapped[str | None] = mapped_column(String(32), nullable=True)  # basic/sprint/advanced
    quality_score: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(32), default="search")  # curated/search/contributed
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)  # AI 推荐理由
