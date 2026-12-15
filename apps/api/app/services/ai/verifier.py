"""自校验与主观题批改。"""
from .llm import chat_json


def grade_answer(stem: str, correct_answer: str, user_answer: str) -> tuple[bool, str]:
    """主观题 AI 批改，返回 (是否正确, 反馈)。"""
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
