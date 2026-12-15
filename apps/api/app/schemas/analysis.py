"""错题复盘 AI 助手：输入一道错题 → AI 分析错因 + 正确解法 + 同类练习题 + B站视频。"""
from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    """学生提交的错题。"""
    stem: str                        # 题干
    my_answer: str                   # 学生的错误答案
    correct_answer: str = ""         # 正确答案（可选，没有则 AI 推断）
    subject: str = "高等数学"         # 科目，用于 B 站搜索


class AnalyzeResponse(BaseModel):
    """AI 复盘结果。"""
    error_cause: str                 # 错因分析
    correct_solution: str            # 正确解法（分步骤）
    key_point: str                   # 涉及的核心知识点
    similar_question: str            # 一道同类练习题
    similar_answer: str              # 同类题答案
    videos: list[dict] = []          # B站推荐视频 [{title, url, up_name, reason}]
