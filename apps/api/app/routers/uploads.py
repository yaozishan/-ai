"""拍照/上传错题入口：一次识别一道题并给出答案与解析。

图片由前端裁剪到单道题后再上传；AI 识别放在后台线程执行，
接口立即返回任务 ID，前端轮询结果，避免公网网关 30 秒超时。
"""
import threading
import uuid
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from ..config import settings
from ..database import Base, SessionLocal, engine
from ..models import MistakeUpload, PracticeAnswer, PracticeSession, Question
from ..services.ai.llm import RateLimitError, chat_vision, _parse_json

Base.metadata.create_all(bind=engine)
router = APIRouter()

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MIME_TYPES = {
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
    ".webp": "image/webp", ".gif": "image/gif",
}
MAX_SIZE = 10 * 1024 * 1024

SOLVE_IMAGE_PROMPT = (
    "你是大学数学题目识别与解答助手。请仔细读取照片中的这一道题目，"
    "给出完整题干、正确答案与解析，严格输出合法 JSON（不要 Markdown 代码块）：\n"
    '{"stem": "完整题干，保留公式与选项，用纯文本或 LaTeX 表示", '
    '"answer": "该题的最终正确答案", '
    '"solution": "清晰的解题步骤与解析，包含关键公式，控制在 250 字以内"}\n'
    "规则：只输出一道题；不需要分析学生错因，只给题目、正确答案与解析。"
    "字符串中的反斜杠（如 LaTeX 公式）请写成双反斜杠。若无法辨认，stem 填空字符串。"
)

# 后台识别任务（单进程部署）
TASKS: dict[str, dict] = {}
TASKS_LOCK = threading.Lock()


async def _read_image(image: UploadFile | None) -> tuple[bytes | None, str, str | None]:
    """校验并读取图片，返回 (bytes, mime_type, 保存后的文件名)。"""
    if not image or not image.filename:
        return None, "", None
    ext = Path(image.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, "仅支持 jpg/jpeg/png/webp/gif 图片")
    data = await image.read()
    if not data:
        return None, "", None
    if len(data) > MAX_SIZE:
        raise HTTPException(413, "图片不能超过 10MB")
    filename = f"{uuid4().hex}{ext}"
    return data, MIME_TYPES[ext], filename


def _compress_for_vision(data: bytes, mime_type: str) -> tuple[bytes, str]:
    """缩放大图，减少视觉 token 与传输耗时。"""
    try:
        from PIL import Image
        img = Image.open(BytesIO(data))
        img.thumbnail((1280, 1280))
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")
        buf = BytesIO()
        img.save(buf, format="JPEG", quality=82, optimize=True)
        return buf.getvalue(), "image/jpeg"
    except Exception:
        return data, mime_type


def _recognize_and_solve(image_bytes: bytes, mime_type: str) -> dict:
    """一次视觉调用得到题干、正确答案与解析。"""
    vision_bytes, vision_mime = _compress_for_vision(image_bytes, mime_type)
    raw = chat_vision(SOLVE_IMAGE_PROMPT, vision_bytes, vision_mime)
    data = _parse_json(raw)
    if not isinstance(data, dict):
        raise ValueError("识别结果格式无效")
    return {
        "stem": str(data.get("stem", "") or "").strip(),
        "answer": str(data.get("answer", "") or "").strip(),
        "solution": str(data.get("solution", "") or "").strip(),
    }


@router.post("/recognize")
async def recognize_mistake(image: UploadFile = File(...)):
    """识别图片中的一道题并给出答案与解析。"""
    data, mime, _ = await _read_image(image)
    if not data:
        raise HTTPException(400, "请选择要识别的图片")
    if not settings.llm_api_key:
        raise HTTPException(400, "未配置 LLM_API_KEY，无法使用图片识别；请先在 .env 中填写 API Key")
    try:
        result = _recognize_and_solve(data, mime)
    except RateLimitError as e:
        raise HTTPException(503, str(e))
    except Exception as e:
        raise HTTPException(500, f"图片识别失败：{e}")
    return {
        "recognized": bool(result["stem"]),
        "model": settings.llm_model,
        **result,
        "message": "识别完成" if result["stem"] else "未能从图片中辨认出题目，请换一张更清晰的照片",
    }


def _run_task(
    task_id: str,
    data: bytes,
    mime: str,
    filename: str | None,
    subject: str,
    course_id: int,
):
    """后台执行 AI 识别与入库，并更新任务状态。"""
    try:
        solved = _recognize_and_solve(data, mime)
        stem = solved["stem"]
        if not stem:
            raise RuntimeError("未能从图片中辨认出题目，请重新框选一道清晰的题目")

        if data and filename:
            (UPLOAD_DIR / filename).write_bytes(data)
            image_url = f"/api/uploads/files/{filename}"
            image_path = filename
        else:
            image_url = None
            image_path = None

        db = SessionLocal()
        try:
            q = Question(
                course_id=course_id,
                kp_ids=[],
                type="short_answer",
                stem=stem,
                answer=solved["answer"] or "待补充",
                solution_md=solved["solution"] or None,
                difficulty=3.0,
                source_type="upload",
            )
            db.add(q)
            db.flush()

            session = db.query(PracticeSession).filter_by(user_id=1, ended_at=None).first()
            if not session:
                session = PracticeSession(user_id=1, course_id=course_id, mode="upload")
                db.add(session)
                db.flush()

            # 上传即记为一次错误作答，便于进入错题集与学习报告统计
            ans = PracticeAnswer(
                session_id=session.id,
                question_id=q.id,
                user_answer="（未填写）",
                is_correct=False,
                ai_feedback=solved["solution"] or None,
            )
            db.add(ans)
            db.flush()

            upload = MistakeUpload(
                question_id=q.id,
                image_path=image_path,
                subject=subject,
                my_answer="",
                ai_solution=solved["solution"] or None,
            )
            db.add(upload)
            db.commit()

            result = {
                "upload_id": upload.id,
                "question_id": q.id,
                "image_url": image_url,
                "recognized": {"stem": stem, "answer": solved["answer"]},
                "answer": solved["answer"],
                "correct_solution": solved["solution"] or None,
                "ai_enabled": True,
                "message": "AI 已识别图片并给出答案与解析，已归档到错题库",
            }
            with TASKS_LOCK:
                TASKS[task_id] = {"status": "done", "result": result}
        finally:
            db.close()
    except RateLimitError as e:
        with TASKS_LOCK:
            TASKS[task_id] = {"status": "error", "error": str(e)}
    except Exception as e:
        with TASKS_LOCK:
            TASKS[task_id] = {"status": "error", "error": f"图片识别失败：{e}"}


@router.post("/mistakes")
async def upload_mistake(
    stem: str = Form(""),
    my_answer: str = Form(""),
    correct_answer: str = Form(""),
    subject: str = Form("高等数学"),
    course_id: int = Form(1),
    image: UploadFile | None = File(None),
):
    """接收单题图片，立即返回任务 ID；识别与解答在后台执行。"""
    data, mime, filename = await _read_image(image)
    if not data:
        raise HTTPException(400, "请选择要识别的图片")
    if not settings.llm_api_key:
        raise HTTPException(400, "未配置 LLM_API_KEY，无法使用图片识别；请先在 .env 中填写 API Key")

    task_id = uuid.uuid4().hex
    with TASKS_LOCK:
        TASKS[task_id] = {"status": "pending"}
    threading.Thread(
        target=_run_task,
        args=(task_id, data, mime, filename, subject, course_id),
        daemon=True,
    ).start()
    return {
        "task_id": task_id,
        "status": "pending",
        "message": "已收到图片，AI 正在识别并解答…",
    }


@router.get("/tasks/{task_id}")
def get_task(task_id: str):
    """查询后台识别任务状态。"""
    with TASKS_LOCK:
        task = TASKS.get(task_id)
    if not task:
        raise HTTPException(404, "任务不存在或已过期，请重新上传")
    return {"task_id": task_id, **task}


@router.get("/files/{filename}")
def get_uploaded_file(filename: str):
    """读取已上传的错题图片。"""
    safe = Path(filename).name
    path = UPLOAD_DIR / safe
    if not path.is_file():
        raise HTTPException(404, "图片不存在")
    return FileResponse(path)
