"""课程体系：school → course → chapter → knowledge_point。"""
from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..database import Base


class School(Base):
    __tablename__ = "school"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128))
    courses: Mapped[list["Course"]] = relationship(back_populates="school")


class Course(Base):
    __tablename__ = "course"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey("school.id"))
    name: Mapped[str] = mapped_column(String(128))
    code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    credit: Mapped[float | None] = mapped_column(Float, nullable=True)
    school: Mapped["School"] = relationship(back_populates="courses")
    chapters: Mapped[list["Chapter"]] = relationship(back_populates="course", cascade="all, delete-orphan")


class Chapter(Base):
    __tablename__ = "chapter"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("course.id"))
    title: Mapped[str] = mapped_column(String(256))
    order: Mapped[int] = mapped_column(Integer, default=0)
    guide_md: Mapped[str | None] = mapped_column(Text, nullable=True)  # 章节精讲
    course: Mapped["Course"] = relationship(back_populates="chapters")
    knowledge_points: Mapped[list["KnowledgePoint"]] = relationship(back_populates="chapter", cascade="all, delete-orphan")


class KnowledgePoint(Base):
    __tablename__ = "knowledge_point"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chapter_id: Mapped[int] = mapped_column(ForeignKey("chapter.id"))
    title: Mapped[str] = mapped_column(String(256))
    card_md: Mapped[str | None] = mapped_column(Text, nullable=True)  # 知识点卡片
    importance: Mapped[float] = mapped_column(Float, default=0.0)  # 重点度 0~1
    difficulty: Mapped[float] = mapped_column(Float, default=0.0)  # 难度度 0~1
    chapter: Mapped["Chapter"] = relationship(back_populates="knowledge_points")
    techniques: Mapped[list["Technique"]] = relationship(back_populates="kp", cascade="all, delete-orphan")


class Technique(Base):
    """解题技巧卡片：{名称, 适用场景, 操作步骤, 口诀, 反例}。"""
    __tablename__ = "technique"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kp_id: Mapped[int] = mapped_column(ForeignKey("knowledge_point.id"))
    name: Mapped[str] = mapped_column(String(128))
    scenario: Mapped[str | None] = mapped_column(Text, nullable=True)
    steps_md: Mapped[str | None] = mapped_column(Text, nullable=True)
    motto: Mapped[str | None] = mapped_column(String(256), nullable=True)
    counterexample_md: Mapped[str | None] = mapped_column(Text, nullable=True)
    kp: Mapped["KnowledgePoint"] = relationship(back_populates="techniques")
