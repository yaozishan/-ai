"""① 知识点总结：课程/章节/知识点/技巧 CRUD + AI 生成卡片。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import Chapter, Course, KnowledgePoint, School, Technique
from ..schemas.course import (
    ChapterOut, CourseOut, GenerateCardRequest, KnowledgePointOut, TechniqueOut,
)
from ..services.ai.summarizer import generate_knowledge_card

router = APIRouter()


# ---------- 课程目录 ----------
@router.get("/courses", response_model=list[CourseOut])
def list_courses(db: Session = Depends(get_db)):
    return db.query(Course).all()


@router.get("/courses/{course_id}/chapters", response_model=list[ChapterOut])
def list_chapters(course_id: int, db: Session = Depends(get_db)):
    return db.query(Chapter).filter_by(course_id=course_id).order_by(Chapter.order).all()


@router.get("/chapters/{chapter_id}/knowledge-points", response_model=list[KnowledgePointOut])
def list_kps(chapter_id: int, db: Session = Depends(get_db)):
    return db.query(KnowledgePoint).filter_by(chapter_id=chapter_id).all()


@router.get("/knowledge-points/{kp_id}", response_model=KnowledgePointOut)
def get_kp(kp_id: int, db: Session = Depends(get_db)):
    kp = db.get(KnowledgePoint, kp_id)
    if not kp:
        raise HTTPException(404, "知识点不存在")
    return kp


@router.get("/knowledge-points/{kp_id}/techniques", response_model=list[TechniqueOut])
def list_techniques(kp_id: int, db: Session = Depends(get_db)):
    return db.query(Technique).filter_by(kp_id=kp_id).all()


# ---------- AI 生成知识点卡片 ----------
@router.post("/knowledge-points/{kp_id}/generate-card", response_model=KnowledgePointOut)
def gen_card(kp_id: int, db: Session = Depends(get_db)):
    """调用 AI 生成知识点卡片并写回。"""
    kp = db.get(KnowledgePoint, kp_id)
    if not kp:
        raise HTTPException(404, "知识点不存在")
    try:
        kp.card_md = generate_knowledge_card(kp.title)
    except Exception as e:
        raise HTTPException(500, f"AI 生成失败：{e}")
    db.commit()
    db.refresh(kp)
    return kp
