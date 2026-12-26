"""自校验与主观题批改。"""
import re

from ...config import settings
from .llm import chat_json


def _normalize(text: str) -> str:
    return re.sub(r"[\s，。,.；;：:、]+", "", text or "").lower()


def grade_answer(stem: str, correct_answer: str, user_answer: str) -> tuple[bool, str]:
    """主观题批改：配置 AI key 时调用大模型，否则用规范化文本比对。"""
    if not settings.llm_api_key:
        ok = _normalize(user_answer) == _normalize(correct_answer)
        return ok, (
            "（未配置 AI key，本地答案比对）回答正确"
            if ok
            else "（未配置 AI key，本地答案比对）与标准答案不一致，请对照解析复盘"
        )

    prompt = (
        f"题目：{stem}\n标准答案：{correct_answer}\n学生答案：{user_answer}\n\n"
        "请判断学生答案是否正确（关键步骤/结论对即算对），并给出简短反馈。"
        '输出 JSON: {{"correct": bool, "feedback": "..."}}'
    )
    try:
        data = chat_json(prompt, system="你是阅卷专家，按给分点对照评分。")
        return bool(data.get("correct", False)), str(data.get("feedback", ""))
    except Exception as e:
        # AI 批改失败时降级为人工待批
        return False, f"AI 批改失败，请人工确认：{e}"
