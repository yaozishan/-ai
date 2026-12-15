"""④ 错题集：作答记录 + 错题查询 + 掌握度。"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import Mastery, PracticeAnswer, PracticeSession, Question
from ..schemas.practice import AnswerOut, AnswerRequest, MistakeOut
from ..services.ai.verifier import grade_answer

router = APIRouter()


@router.post("/answer", response_model=AnswerOut)
def submit_answer(req: AnswerRequest, db: Session = Depends(get_db)):
    """提交一次作答，自动判对错（客观题直接比，主观题调 AI）。"""
    q = db.get(Question, req.question_id)
    if not q:
        raise HTTPException(404, "题目不存在")

    # 客观题直接比对；主观题调 AI 批改
    if q.type in ("choice", "fill"):
        is_correct = (req.user_answer.strip() == q.answer.strip())
        feedback = None
    else:
        is_correct, feedback = grade_answer(q.stem, q.answer, req.user_answer)

    # 找一个进行中的 session，没有就新建
    session = db.query(PracticeSession).filter_by(
        user_id=1, course_id=req.course_id, ended_at=None
    ).first()
    if not session:
        session = PracticeSession(user_id=1, course_id=req.course_id, mode="single")
        db.add(session)
        db.flush()

    ans = PracticeAnswer(
        session_id=session.id, question_id=q.id,
        user_answer=req.user_answer, is_correct=is_correct,
        ai_feedback=feedback,
    )
    db.add(ans)
    db.commit()
    db.refresh(ans)
    return AnswerOut(
        id=ans.id, question_id=ans.question_id, user_answer=ans.user_answer,
        is_correct=ans.is_correct, ai_feedback=ans.ai_feedback,
        created_at=ans.created_at,
    )


@router.get("/mistakes", response_model=list[MistakeOut])
def list_mistakes(course_id: int | None = None, db: Session = Depends(get_db)):
    """列出所有错题（含题目信息），按知识点聚类由前端做。"""
    q = db.query(PracticeAnswer).filter_by(is_correct=False)
    rows = []
    for a in q.all():
        question = db.get(Question, a.question_id)
        if not question:
            continue
        if course_id and question.course_id != course_id:
            continue
        rows.append(MistakeOut(
            answer_id=a.id, question_id=a.question_id, stem=question.stem,
            user_answer=a.user_answer, correct_answer=question.answer,
            error_type=a.error_type, ai_root_cause=a.ai_root_cause,
            kp_ids=question.kp_ids or [], created_at=a.created_at,
        ))
    return rows


@router.get("/mastery")
def get_mastery(db: Session = Depends(get_db)):
    """掌握度雷达图数据：每个知识点的 level。"""
    rows = db.query(Mastery).filter_by(user_id=1).all()
    return [{"kp_id": r.kp_id, "level": r.level} for r in rows]
