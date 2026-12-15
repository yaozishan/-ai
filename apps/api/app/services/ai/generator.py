"""AI 出题引擎：检索锚点 → 构造 Prompt → 生成 → 自校验。"""
from pathlib import Path

from sqlalchemy.orm import Session

from ...models import KnowledgePoint, Question
from ...schemas.question import GenerateRequest, QuestionOut
from . import difficulty
from .llm import chat_json

PROMPT_DIR = Path(__file__).resolve().parents[4] / "packages" / "prompts"


def _load_prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


def generate_questions(db: Session, req: GenerateRequest) -> list[QuestionOut]:
    """按知识点 + 目标难度生成模拟题。"""
    kps = [db.get(KnowledgePoint, kid) for kid in req.kp_ids]
    kps = [k for k in kps if k]
    if not kps:
        raise ValueError("知识点不存在")

    kp_block = "\n\n".join(f"【{k.title}】\n{k.card_md or '（暂无卡片）'}" for k in kps)

    results: list[Question] = []
    for _ in range(req.count):
        anchors = difficulty.retrieve_anchors(db, req.kp_ids, req.difficulty)
        anchor_block = "\n".join(
            f"例{i+1}: {a.stem}（答案：{a.answer}）" for i, a in enumerate(anchors)
        ) or "（暂无同难度真题，请按目标难度自由生成）"

        prompt = _load_prompt("generate_question.md").format(
            course=f"课程#{kps[0].chapter.course_id}",
            knowledge_point=kp_block,
            target_difficulty=req.difficulty,
            type=req.type,
            anchor=anchor_block,
        )
        data = chat_json(prompt)
        # 自校验：难度偏差 >0.5 则重生成一次
        if abs(float(data.get("self_difficulty", req.difficulty)) - req.difficulty) > 0.5:
            data = chat_json(prompt)

        q = Question(
            course_id=req.course_id, kp_ids=req.kp_ids, type=req.type,
            stem=data["stem"], options=data.get("options"),
            answer=data["answer"], solution_md=data.get("solution_md"),
            difficulty=float(data.get("self_difficulty", req.difficulty)),
            source_type="ai_generated",
        )
        db.add(q)
        db.flush()
        results.append(q)
    db.commit()
    return [QuestionOut.model_validate(q, from_attributes=True) for q in results]
