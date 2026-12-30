"""学习报告：每周错题数量、正确率变化、薄弱知识点排行 + PDF 导出。"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from weasyprint import HTML
from sqlalchemy.orm import Session

from ..deps import get_db
from ..models import KnowledgePoint, PracticeAnswer, Question
from ..topic_utils import topic_kp_title

router = APIRouter()


def _week_start(dt: datetime) -> datetime:
    d = dt.date()
    return datetime.combine(d - timedelta(days=d.weekday()), datetime.min.time())


def build_summary(db: Session) -> dict:
    answers = db.query(PracticeAnswer).all()
    kp_map = {k.id: k.title for k in db.query(KnowledgePoint).all()}
    q_map = {q.id: q for q in db.query(Question).all()}

    # 按周聚合（最近 8 周）
    week_buckets: dict[datetime, dict] = {}
    for a in answers:
        ws = _week_start(a.created_at or datetime.now())
        b = week_buckets.setdefault(ws, {"total": 0, "mistakes": 0, "correct": 0})
        b["total"] += 1
        if a.is_correct:
            b["correct"] += 1
        else:
            b["mistakes"] += 1

    now_week = _week_start(datetime.now())
    weekly = []
    for i in range(7, -1, -1):
        ws = now_week - timedelta(weeks=i)
        b = week_buckets.get(ws, {"total": 0, "mistakes": 0, "correct": 0})
        weekly.append({
            "week_start": ws.date().isoformat(),
            "label": f"{ws.month}/{ws.day} 周",
            "mistakes": b["mistakes"],
            "total": b["total"],
            "accuracy": round(b["correct"] * 100 / b["total"], 1) if b["total"] else 0.0,
        })

    # 薄弱知识点排行（按错题次数）；无知识点标签的拍照录入题，按题干自动归入不定积分/微分计算等
    title_to_id = {title: kid for kid, title in kp_map.items()}
    kp_counter: dict[str, int] = {}
    for a in answers:
        if a.is_correct:
            continue
        q = q_map.get(a.question_id)
        if not q:
            continue
        titles = [kp_map[kid] for kid in (q.kp_ids or []) if kid in kp_map]
        if not titles:
            inferred = topic_kp_title(q.stem)
            if inferred:
                titles = [inferred]
        for title in titles:
            kp_counter[title] = kp_counter.get(title, 0) + 1
    weak_points = [
        {
            "kp_id": title_to_id.get(title, -1000 - sum(ord(c) for c in title)),
            "title": title,
            "mistakes": cnt,
        }
        for title, cnt in sorted(kp_counter.items(), key=lambda x: (-x[1], x[0]))
    ]

    total = len(answers)
    mistakes = sum(1 for a in answers if not a.is_correct)
    return {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "totals": {
            "total_answers": total,
            "total_mistakes": mistakes,
            "accuracy": round((total - mistakes) * 100 / total, 1) if total else 0.0,
            "weak_kp_count": len(weak_points),
        },
        "weekly": weekly,
        "weak_points": weak_points,
    }


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    return build_summary(db)


@router.get("/pdf")
def export_pdf(db: Session = Depends(get_db)):
    data = build_summary(db)
    t = data["totals"]
    weekly_rows = "".join(
        f"<tr><td>{w['label']}</td><td>{w['mistakes']}</td><td>{w['total']}</td><td>{w['accuracy']}%</td></tr>"
        for w in data["weekly"]
    )
    kp_rows = "".join(
        f"<tr><td>{i + 1}</td><td>{k['title']}</td><td>{k['mistakes']}</td></tr>"
        for i, k in enumerate(data["weak_points"])
    ) or '<tr><td colspan="3" style="text-align:center;color:#888">暂无错题知识点统计</td></tr>'

    top_kp = data["weak_points"][0]["title"] if data["weak_points"] else "暂无"
    html = f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<style>
@page {{ size: A4; margin: 20mm; }}
body {{ font-family: "Noto Sans CJK SC", "Microsoft YaHei", sans-serif; color: #1e293b; }}
h1 {{ color: #4f46e5; margin-bottom: 4px; }}
.sub {{ color: #64748b; font-size: 12px; margin-bottom: 20px; }}
.cards {{ display: flex; gap: 12px; margin-bottom: 24px; }}
.card {{ flex: 1; border: 1px solid #e2e8f0; border-radius: 10px; padding: 12px; text-align: center; }}
.card b {{ font-size: 22px; color: #4f46e5; display: block; }}
.card span {{ font-size: 11px; color: #64748b; }}
h2 {{ font-size: 15px; margin: 22px 0 8px; border-left: 3px solid #4f46e5; padding-left: 8px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
th, td {{ border: 1px solid #e2e8f0; padding: 7px 10px; text-align: left; }}
th {{ background: #f1f5f9; }}
.advice {{ background: #eef2ff; padding: 12px; border-radius: 8px; font-size: 12px; line-height: 1.8; }}
</style></head><body>
<h1>错题复盘 · 学习报告</h1>
<div class="sub">生成时间：{data['generated_at']} · 错题复盘 AI 助手</div>
<div class="cards">
  <div class="card"><b>{t['total_answers']}</b><span>累计作答</span></div>
  <div class="card"><b>{t['total_mistakes']}</b><span>累计错题</span></div>
  <div class="card"><b>{t['accuracy']}%</b><span>总体正确率</span></div>
  <div class="card"><b>{t['weak_kp_count']}</b><span>薄弱知识点</span></div>
</div>
<h2>每周错题数量与正确率变化</h2>
<table><thead><tr><th>周次</th><th>错题数</th><th>作答数</th><th>正确率</th></tr></thead><tbody>{weekly_rows}</tbody></table>
<h2>薄弱知识点排行</h2>
<table><thead><tr><th>排名</th><th>知识点</th><th>错题次数</th></tr></thead><tbody>{kp_rows}</tbody></table>
<h2>复习建议</h2>
<div class="advice">优先复盘「{top_kp}」相关错题，使用「举一反三」生成同知识点变式题检验掌握程度；
结合「推荐课程」补课，并在一周后按艾宾浩斯节奏二次复习。</div>
</body></html>"""
    pdf = HTML(string=html).write_pdf()
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="review-report.pdf"'},
    )
