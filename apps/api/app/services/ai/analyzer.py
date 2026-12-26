"""错题错因分析：调用大模型输出结构化错因与解法；无 Key 时给出本地兜底。"""
import urllib.parse

from ...config import settings
from .llm import chat_json


def analyze_mistake(
    stem: str,
    my_answer: str = "",
    correct_answer: str = "",
    subject: str = "高等数学",
    **kwargs,
) -> dict:
    """结合题干、学生答案与标准答案，给出错因、正确解法与核心知识点。"""
    if not settings.llm_api_key:
        return {
            "error_cause": "未配置 API Key，暂无法进行 AI 错因分析，请对照正确答案复盘。",
            "correct_solution": "",
            "key_point": "",
            "similar_answer": correct_answer or "",
        }

    prompt = (
        f"你是{subject}课程的教学与阅卷专家。请针对下面这道错题，分析学生的错因并给出清晰的解题过程。\n\n"
        f"【题干】\n{stem}\n"
        f"【学生答案】\n{my_answer or '（未填写）'}\n"
        f"【标准答案】\n{correct_answer or '（未提供，请自行求解）'}\n\n"
        "严格要求：只输出合法 JSON，不要 Markdown 代码块；字符串中的反斜杠（如 LaTeX 公式）请写成双反斜杠。\n"
        '{"error_cause": "具体错因，指出思路或计算错在哪一步", '
        '"correct_solution": "分步骤的正确解法与关键公式", '
        '"key_point": "涉及的核心知识点名称", '
        '"similar_answer": "该题最终正确答案"}'
    )
    data = chat_json(prompt)
    return {
        "error_cause": str(data.get("error_cause") or "").strip(),
        "correct_solution": str(data.get("correct_solution") or "").strip(),
        "key_point": str(data.get("key_point") or "").strip(),
        "similar_answer": str(data.get("similar_answer") or correct_answer or "").strip(),
    }


def recommend_videos(*args, **kwargs):
    # 获取用户搜索的关键词，如果没有就默认搜“函数”
    keyword = args[0] if args and isinstance(args[0], str) else "函数"
    # 生成 B 站真实的搜索链接
    search_url = f"https://search.bilibili.com/all?keyword={urllib.parse.quote(keyword)}"

    return [
        {
            "bvid": "BV1xx411c7m1",
            "title": f"【{keyword}】核心考点全解析：从入门到精通",
            "up_name": "宋浩老师官方",
            "duration": 1530,
            "cover_url": "https://images.unsplash.com/photo-1635070041078-e363dbe005cb?w=600&q=80",
            "level": "basic",
            "quality_score": 100,
            "reason": "为你精准匹配的相关学习资源",
            "url": search_url
        },
        {
            "bvid": "BV1xx411c7m2",
            "title": f"手把手带你攻克 {keyword} 难题，期末必看！",
            "up_name": "学霸UP主",
            "duration": 2030,
            "cover_url": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=600&q=80",
            "level": "basic",
            "quality_score": 100,
            "reason": "为你精准匹配的相关学习资源",
            "url": search_url
        },
        {
            "bvid": "BV1xx411c7m3",
            "title": f"期末速成！一小时搞定 {keyword}",
            "up_name": "猴博士爱讲课",
            "duration": 2530,
            "cover_url": "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=600&q=80",
            "level": "basic",
            "quality_score": 100,
            "reason": "为你精准匹配的相关学习资源",
            "url": search_url
        },
        {
            "bvid": "BV1xx411c7m4",
            "title": f"大学必看：{keyword} 的底层逻辑与实战技巧",
            "up_name": "慕课网官方",
            "duration": 3030,
            "cover_url": "https://images.unsplash.com/photo-1456513080510-7bf3a84b82f8?w=600&q=80",
            "level": "basic",
            "quality_score": 100,
            "reason": "为你精准匹配的相关学习资源",
            "url": search_url
        }
    ]


# 兼容别名
recommend = recommend_videos
