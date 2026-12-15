"""错题复盘核心接口。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import PracticeAnswer, PracticeSession, Question
from ..schemas.analysis import AnalyzeRequest, AnalyzeResponse
from ..services.ai.analyzer import analyze_mistake, recommend_videos

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest, db: Session = Depends(get_db)):
    """核心功能：输入一道错题 → AI 复盘（错因+解法+同类题+B站视频）。"""
    try:
        result = analyze_mistake(req.stem, req.my_answer, req.correct_answer, req.subject)
    except Exception as e:
        raise HTTPException(500, f"AI 分析失败：{e}（请确认已配置 API key 并安装 litellm）")

    # 搜 B 站视频
    videos = recommend_videos(req.subject, result.get("key_point", ""), topk=3)

    # 存入错题集
    try:
        session = db.query(PracticeSession).filter_by(user_id=1, ended_at=None).first()
        if not session:
            session = PracticeSession(user_id=1, course_id=1, mode="mistake_review")
            db.add(session)
            db.flush()
        # 把错题存为 Question + PracticeAnswer
        q = Question(
            course_id=1, kp_ids=[], type="short_answer",
            stem=req.stem, answer=req.correct_answer or result.get("similar_answer", ""),
            solution_md=result.get("correct_solution", ""),
            difficulty=3.0, source_type="upload",
        )
        db.add(q)
        db.flush()
        ans = PracticeAnswer(
            session_id=session.id, question_id=q.id,
            user_answer=req.my_answer, is_correct=False,
            ai_root_cause=result.get("error_cause", ""),
            ai_feedback=result.get("correct_solution", ""),
        )
        db.add(ans)
        db.commit()
    except Exception:
        db.rollback()

    return AnalyzeResponse(
        error_cause=result.get("error_cause", ""),
        correct_solution=result.get("correct_solution", ""),
        key_point=result.get("key_point", ""),
        similar_question=result.get("similar_question", ""),
        similar_answer=result.get("similar_answer", ""),
        videos=videos,
    )
