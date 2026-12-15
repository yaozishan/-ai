"""③ 推荐课程：B 站学习资源搜索 + 排序。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import BilibiliResource, KnowledgePoint
from ..schemas.recommend import RecommendOut, RecommendRequest
from ..services.recommend.bilibili import search_and_rank

router = APIRouter()


@router.get("/db", response_model=list[RecommendOut])
def list_db_resources(kp_id: int | None = None, db: Session = Depends(get_db)):
    """列出已入库的精选资源。"""
    q = db.query(BilibiliResource)
    if kp_id:
        all_r = q.all()
        return [_to_out(x) for x in all_r if kp_id in (x.kp_ids or [])]
    return [_to_out(x) for x in q.all()]


@router.post("/search", response_model=list[RecommendOut])
def search(req: RecommendRequest, db: Session = Depends(get_db)):
    """实时搜索 B 站 + AI 排序，结果可选入库。"""
    kp_title = None
    if req.kp_id:
        kp = db.get(KnowledgePoint, req.kp_id)
        if kp:
            kp_title = kp.title
    try:
        results = search_and_rank(req.course_id, kp_title, req.user_level, req.topk)
    except Exception as e:
        raise HTTPException(500, f"B 站搜索失败：{e}")
    return results


def _to_out(r: BilibiliResource) -> RecommendOut:
    return RecommendOut(
        bvid=r.bvid, title=r.title, up_name=r.up_name, duration=r.duration,
        cover_url=r.cover_url, level=r.level, quality_score=r.quality_score,
        reason=r.reason, url=f"https://www.bilibili.com/video/{r.bvid}",
    )
