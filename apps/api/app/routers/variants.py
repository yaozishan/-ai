"""举一反三：根据当前错题生成 1~3 道同知识点变式题。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..config import settings
from ..deps import get_db
from ..models import KnowledgePoint, Question
from ..schemas.variants import VariantOut, VariantRequest, VariantsResponse
from ..services.ai.llm import chat_json

router = APIRouter()


def _infer_kp_ids(db: Session, q: Question) -> list[int]:
    """优先用题目已关联知识点；否则按题干关键词匹配知识点标题。"""
    if q.kp_ids:
        return list(q.kp_ids)
    for kp in db.query(KnowledgePoint).all():
        title = kp.title.strip()
        if title and title in q.stem:
            return [kp.id]
    # 匹配不到时不要强行套用第一个知识点，避免把上传的积分题误标成「极限的计算」
    return []


def _ai_variants(db: Session, q: Question, kp_ids: list[int], req: VariantRequest) -> list[Question]:
    kps = [db.get(KnowledgePoint, kid) for kid in kp_ids]
    kp_text = "、".join(k.title for k in kps if k) or "该题涉及的核心知识点"
    target_diff = req.difficulty if req.difficulty is not None else q.difficulty
    prompt = (
        f"你是大学课程命题专家。请基于下面这道错题，生成 {req.count} 道同知识点的变式题，"
        "用于检验学生是否真正掌握（改变数值、条件或设问角度，但核心考点一致）。\n\n"
        f"【原错题】\n{q.stem}\n"
        f"【参考答案】\n{q.answer}\n"
        f"【核心知识点】\n{kp_text}\n"
        f"【目标难度】\n{target_diff}（1~5）\n\n"
        "严格要求：只输出合法 JSON，不要 Markdown 代码块，格式如下：\n"
        '{"items":[{"stem":"题干","options":null或{"A":"..."},"answer":"答案",'
        '"solution_md":"简要解题思路","difficulty":3.0}]}'
    )
    data = chat_json(prompt)
    items = data.get("items") or data.get("variants") or []
    if not isinstance(items, list) or not items:
        raise ValueError("AI 未返回变式题")

    created: list[Question] = []
    for item in items[: req.count]:
        stem = str(item.get("stem", "")).strip()
        if not stem:
            continue
        new_q = Question(
            course_id=q.course_id,
            kp_ids=kp_ids,
            type="choice" if item.get("options") else "short_answer",
            stem=stem,
            options=item.get("options"),
            answer=str(item.get("answer", "")),
            solution_md=item.get("solution_md"),
            difficulty=float(item.get("difficulty", target_diff)),
            source_type="ai_generated",
        )
        db.add(new_q)
        created.append(new_q)
    if not created:
        raise ValueError("AI 返回的变式题格式无效")
    db.commit()
    for new_q in created:
        db.refresh(new_q)
    return created


def _similar_from_bank(db: Session, q: Question, kp_ids: list[int], count: int) -> list[Question]:
    """未配置 AI key 时，从题库按同知识点优先挑相似题。"""
    candidates = [x for x in db.query(Question).all() if x.id != q.id]
    same_kp = [x for x in candidates if set(x.kp_ids or []) & set(kp_ids)]
    same_course = [x for x in candidates if x.course_id == q.course_id and x not in same_kp]
    return (same_kp + same_course)[:count]


@router.post("/variants", response_model=VariantsResponse)
def generate_variants(req: VariantRequest, db: Session = Depends(get_db)):
    q = db.get(Question, req.question_id)
    if not q:
        raise HTTPException(404, "原题不存在，请先选择一道错题")

    kp_ids = _infer_kp_ids(db, q)
    kp_names = [k.title for k in (db.get(KnowledgePoint, kid) for kid in kp_ids) if k]
    knowledge_point = "、".join(kp_names) or None

    if settings.llm_api_key:
        try:
            created = _ai_variants(db, q, kp_ids, req)
            return VariantsResponse(
                mode="ai",
                note=f"AI 已围绕「{knowledge_point or '当前错题'}」生成 {len(created)} 道变式题",
                base_question=q.stem,
                knowledge_point=knowledge_point,
                variants=[VariantOut.model_validate(x, from_attributes=True) for x in created],
            )
        except Exception as e:
            note = f"AI 生成失败（{e}），已改用题库相似题"

        similar = _similar_from_bank(db, q, kp_ids, req.count)
        return VariantsResponse(
            mode="similar",
            note=note,
            base_question=q.stem,
            knowledge_point=knowledge_point,
            variants=[VariantOut.model_validate(x, from_attributes=True) for x in similar],
        )

    similar = _similar_from_bank(db, q, kp_ids, req.count)
    note = (
        "未配置 LLM_API_KEY，当前从题库推荐同知识点相似题；配置后可 AI 生成定制变式题"
        if similar
        else "题库暂无同知识点相似题，配置 LLM_API_KEY 后可由 AI 生成变式题"
    )
    return VariantsResponse(
        mode="similar",
        note=note,
        base_question=q.stem,
        knowledge_point=knowledge_point,
        variants=[VariantOut.model_validate(x, from_attributes=True) for x in similar],
    )
