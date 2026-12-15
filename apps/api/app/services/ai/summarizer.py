"""知识点总结生成器。"""
from pathlib import Path

from .llm import chat

PROMPT_DIR = Path(__file__).resolve().parents[4] / "packages" / "prompts"


def generate_knowledge_card(kp_title: str) -> str:
    """调用 AI 生成知识点卡片 Markdown。"""
    prompt = (PROMPT_DIR / "summarize_knowledge.md").read_text(encoding="utf-8").format(
        kp=kp_title,
    )
    return chat(prompt, system="你是大学课程教学专家，擅长把知识点讲清楚并给出解题技巧。")
