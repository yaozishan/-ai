"""按题干特征识别数学题型，供相似题推荐与学习报告共用。"""

TOPIC_RULES = [
    ("infinitesimal", "无穷小比较", ("等价无穷小", "无穷小")),
    # 微分需排在积分之前：微分题常同时出现 dy 与 dx，避免被积分的 dx 抢先命中
    ("differential", "微分计算", ("微分", "dy", "du", "dv", "\\mathrm{d}y", "\\mathrm{d}u", "d(")),
    ("integral", "不定积分", ("\\int", "∫", "积分", "dx")),
    ("limit", "极限的计算", ("\\lim", "lim(", "极限")),
    ("derivative", "导数计算", ("求导", "导数", "f'(", "y'", "\\frac{d}")),
    ("matrix", "矩阵与行列式", ("矩阵", "行列式", "det(")),
]
MATH_TOKENS = (
    "\\int", "∫", "dx", "dy", "du", "dv", "微分", "\\mathrm{d}", "d(",
    "sin", "cos", "tan", "ln", "sqrt", "√",
    "arcsin", "arccos", "arctan", "lim", "x²", "x^2", "x³", "x^3", "e^",
)
TOPIC_KP_TITLES = {
    "infinitesimal": "无穷小比较",
    "differential": "微分计算",
    "integral": "不定积分",
    "limit": "极限的计算",
    "derivative": "导数计算",
    "matrix": "矩阵与行列式",
}


def detect_topic(stem: str) -> tuple[str | None, str | None]:
    """返回 (题型标识, 知识点名称)；无法识别时返回 (None, None)。"""
    s = (stem or "").lower()
    for key, name, kws in TOPIC_RULES:
        if any(k.lower() in s for k in kws):
            return key, name
    return None, None


def topic_kp_title(stem: str) -> str | None:
    """仅返回识别出的知识点名称。"""
    return detect_topic(stem)[1]
