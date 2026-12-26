"""④ 错题集：作答记录 + 错题查询 + 掌握度 + 拍照作答判分。"""
import threading
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from ..config import settings
from ..deps import get_db
from ..models import Mastery, PracticeAnswer, PracticeSession, Question
from ..schemas.practice import AnswerOut, AnswerRequest, MistakeOut
from ..services.ai.llm import RateLimitError, _parse_json, chat_vision
from ..services.ai.verifier import grade_answer
from .uploads import UPLOAD_DIR, _compress_for_vision

router = APIRouter()

# 后台拍照判分任务
ANSWER_TASKS: dict[str, dict] = {}
ANSWER_TASKS_LOCK = threading.Lock()

GRADE_IMAGE_PROMPT = (
    "你是大学数学阅卷专家。照片中是学生对一道题的手写解答，请识别手写内容并对照标准答案判断是否掌握。\n"
    "严格输出合法 JSON（不要 Markdown 代码块）：\n"
    '{"recognized": "识别出的学生答案或关键步骤，用纯文本或 LaTeX 表示", '
    '"correct": true或false, '
    '"feedback": "简短批改反馈，指出对错与关键原因，50 字以内"}\n'
    "规则：结论等价或关键方法正确即判 correct=true；书写形式不同但数学等价也算对；"
    "若照片中没有可辨认的解答，recognized 填空字符串、correct 填 false。"
    "字符串中的反斜杠（如 LaTeX 公式）请写成双反斜杠。"
)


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
        is_correct=is_correct, ai_feedback=ans.ai_feedback,
        created_at=ans.created_at,
    )


def _run_answer_task(
    task_id: str,
    data: bytes,
    mime: str,
    filename: str,
    question_id: int,
    course_id: int,
):
    """后台识别手写答案并判分入库。"""
    try:
        from ..database import SessionLocal
        db = SessionLocal()
        try:
            q = db.get(Question, question_id)
            if not q:
                raise RuntimeError("题目不存在")

            prompt = (
                f"{GRADE_IMAGE_PROMPT}\n\n"
                f"【题目】\n{q.stem}\n"
                f"【标准答案】\n{q.answer}\n"
            )
            vision_bytes, vision_mime = _compress_for_vision(data, mime)
            raw = chat_vision(prompt, vision_bytes, vision_mime)
            parsed = _parse_json(raw)
            if not isinstance(parsed, dict):
                raise ValueError("判分结果格式无效")
            recognized = str(parsed.get("recognized", "") or "").strip()
            correct = bool(parsed.get("correct", False))
            feedback = str(parsed.get("feedback", "") or "").strip() or None
            if not recognized and not correct:
                raise RuntimeError("未能从照片中辨认出手写答案，请重新框选或换张更清晰的照片")

            (UPLOAD_DIR / filename).write_bytes(data)
            image_url = f"/api/uploads/files/{filename}"

            session = db.query(PracticeSession).filter_by(
                user_id=1, course_id=course_id, ended_at=None
            ).first()
            if not session:
                session = PracticeSession(user_id=1, course_id=course_id, mode="single")
                db.add(session)
                db.flush()

            ans = PracticeAnswer(
                session_id=session.id,
                question_id=q.id,
                user_answer=recognized,
                is_correct=correct,
                ai_feedback=feedback,
            )
            db.add(ans)
            db.commit()
            db.refresh(ans)

            result = {
                "id": ans.id,
                "question_id": ans.question_id,
                "user_answer": ans.user_answer,
                "is_correct": ans.is_correct,
                "ai_feedback": ans.ai_feedback,
                "created_at": ans.created_at.isoformat(),
                "image_url": image_url,
            }
            with ANSWER_TASKS_LOCK:
                ANSWER_TASKS[task_id] = {"status": "done", "result": result}
        finally:
            db.close()
    except RateLimitError as e:
        with ANSWER_TASKS_LOCK:
            ANSWER_TASKS[task_id] = {"status": "error", "error": str(e)}
    except Exception as e:
        with ANSWER_TASKS_LOCK:
            ANSWER_TASKS[task_id] = {"status": "error", "error": f"拍照判分失败：{e}"}


@router.post("/answer-image")
async def submit_answer_image(
    question_id: int = Form(...),
    course_id: int = Form(1),
    image: UploadFile = File(...),
):
    """上传手写答案照片，立即返回任务 ID；识别与判分在后台执行。"""
    if not settings.llm_api_key:
        raise HTTPException(400, "未配置 LLM_API_KEY，无法识别手写答案")
    ext = Path(image.filename or "").suffix.lower()
    if ext not in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
        raise HTTPException(400, "仅支持 jpg/jpeg/png/webp/gif 图片")
    data = await image.read()
    if not data:
        raise HTTPException(400, "请选择图片")
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(413, "图片不能超过 10MB")
    mime = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
        ".webp": "image/webp", ".gif": "image/gif",
    }[ext]
    filename = f"{uuid.uuid4().hex}{ext}"
    task_id = uuid.uuid4().hex
    with ANSWER_TASKS_LOCK:
        ANSWER_TASKS[task_id] = {"status": "pending"}
    threading.Thread(
        target=_run_answer_task,
        args=(task_id, data, mime, filename, question_id, course_id),
        daemon=True,
    ).start()
    return {"task_id": task_id, "status": "pending", "message": "已收到手写答案，AI 正在识别并判分…"}


@router.get("/tasks/{task_id}")
def get_answer_task(task_id: str):
    """查询拍照判分任务状态。"""
    with ANSWER_TASKS_LOCK:
        task = ANSWER_TASKS.get(task_id)
    if not task:
        raise HTTPException(404, "任务不存在或已过期，请重新提交")
    return {"task_id": task_id, **task}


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
