"""难度对齐：从真题库统计难度分布，为出题采样目标难度。"""
from collections import Counter

from sqlalchemy.orm import Session

from ...models import Question


def difficulty_histogram(db: Session, course_id: int) -> dict:
    """返回该课程真题的难度分布直方图 {难度档: 数量}。"""
    qs = db.query(Question).filter_by(course_id=course_id, source_type="official").all()
    buckets = Counter()
    for q in qs:
        buckets[round(q.difficulty)] += 1
    return dict(buckets)


def sample_target_difficulties(histogram: dict, n: int) -> list[float]:
    """按真题难度分布采样 n 个目标难度。分布为空时默认全 3.0。"""
    if not histogram:
        return [3.0] * n
    total = sum(histogram.values())
    targets = []
    for bucket, count in sorted(histogram.items()):
        take = round(n * count / total)
        targets.extend([float(bucket)] * take)
    # 补齐/截断
    while len(targets) < n:
        targets.append(3.0)
    return targets[:n]


def retrieve_anchors(db: Session, kp_ids: list[int], difficulty: float, topk: int = 3) -> list[Question]:
    """检索同知识点、同难度的真题作为风格锚点。

    M1：简单按难度差排序（无向量库）。M2 切 pgvector 后改用 embedding 相似度。
    """
    qs = db.query(Question).filter_by(source_type="official").all()
    scored = []
    for q in qs:
        if not (set(kp_ids) & set(q.kp_ids or [])):
            continue
        diff = abs(q.difficulty - difficulty)
        scored.append((diff, q))
    scored.sort(key=lambda x: x[0])
    return [q for _, q in scored[:topk]]
