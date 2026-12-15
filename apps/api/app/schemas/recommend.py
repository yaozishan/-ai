from pydantic import BaseModel


class RecommendOut(BaseModel):
    bvid: str
    title: str
    up_name: str | None = None
    duration: int | None = None
    cover_url: str | None = None
    level: str | None = None
    quality_score: float = 0.0
    reason: str | None = None
    url: str


class RecommendRequest(BaseModel):
    course_id: int
    kp_id: int | None = None
    user_level: str = "basic"  # basic/sprint/advanced
    topk: int = 5
