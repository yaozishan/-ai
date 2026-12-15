"""② 真题 & 模拟题：题目查询 + AI 出题。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import Question
from ..schemas.question import GenerateRequest, QuestionOut
from ..services.ai.generator import generate_questions

router = APIRouter()


@router.get("", response_model=list[QuestionOut])
def list_questions(course_id: int | None = None, kp_id: int | None = None,
                   source_type: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Question)
    if course_id:
        q = q.filter_by(course_id=course_id)
    if source_type:
        q = q.filter_by(source_type=source_type)
    if kp_id:
        # SQLite JSON 简单包含查询；M2 切 pgvector 后改用专门索引
        all_q = q.all()
        return [x for x in all_q if kp_id in (x.kp_ids or [])]
    return q.all()


@router.get("/{question_id}", response_model=QuestionOut)
def get_question(question_id: int, db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(404, "题目不存在")
    return q


@router.post("/generate", response_model=list[QuestionOut])
def generate(req: GenerateRequest, db: Session = Depends(get_db)):
    """AI 出题：按知识点 + 目标难度生成模拟题。"""
    try:
        created = generate_questions(db, req)
    except Exception as e:
        raise HTTPException(500, f"AI 出题失败：{e}")
    return created
