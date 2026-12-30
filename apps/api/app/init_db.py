"""建表 + 写入示例数据，方便快速体验。"""
from datetime import datetime, timedelta

from .database import Base, SessionLocal, engine
from .models import (
    Chapter, Course, KnowledgePoint, PastExam, PracticeAnswer, PracticeSession,
    Question, School, Technique,
)


def _seed_practice(db):
    """补齐示例作答记录，让举一反三与学习报告开箱即有数据。"""
    if db.query(PracticeAnswer).first():
        return

    extra = [
        Question(
            exam_id=None, course_id=1, kp_ids=[1], type="short_answer",
            stem="求极限 lim(x→0)(1 - cos 2x)/x²",
            answer="2", solution_md="1 - cos 2x ~ (2x)²/2 = 2x²，故极限为 2。",
            difficulty=2.5, source_type="ai_generated",
        ),
        Question(
            exam_id=None, course_id=1, kp_ids=[1], type="choice",
            stem="当 x→0 时，与 tan x - x 等价的无穷小是？",
            options={"A": "x²/2", "B": "x³/3", "C": "x³", "D": "2x³"},
            answer="B", solution_md="tan x = x + x³/3 + o(x³)，故 tan x - x ~ x³/3。",
            difficulty=3.5, source_type="ai_generated",
        ),
        Question(
            exam_id=None, course_id=1, kp_ids=[3], type="short_answer",
            stem="设 f(x) = x² sin(1/x)（x≠0），求 f'(1)",
            answer="2sin(1) - cos(1)",
            solution_md="乘积求导与链式法则：f'(x)=2x sin(1/x) - cos(1/x)。",
            difficulty=3.0, source_type="ai_generated",
        ),
        Question(
            exam_id=None, course_id=1, kp_ids=[], type="short_answer",
            stem="求函数 y = x³ - 2x 的微分 dy",
            answer="dy = (3x² - 2)dx",
            solution_md="由微分定义 dy = y'dx，先求导 y' = 3x² - 2，故 dy = (3x² - 2)dx。",
            difficulty=2.0, source_type="official",
        ),
        Question(
            exam_id=None, course_id=1, kp_ids=[], type="short_answer",
            stem="设 y = ln(1 + x²)，求微分 dy",
            answer="dy = 2x/(1+x²) dx",
            solution_md="复合函数求导得 y' = 2x/(1+x²)，故 dy = y'dx = 2x/(1+x²) dx。",
            difficulty=2.5, source_type="official",
        ),
    ]
    db.add_all(extra)
    db.flush()

    session = PracticeSession(user_id=1, course_id=1, mode="demo")
    db.add(session)
    db.flush()

    # 最近 4 周，正确率逐步提升；错题集中在极限与导数知识点
    plan = [
        (3, 6, [1, 1, 2, 3], [False, False, False, True]),
        (2, 3, [1, 2, 4, 5], [False, True, False, True]),
        (1, 4, [1, 3, 4, 5], [False, True, True, True]),
        (0, 2, [1, 3, 4, 5], [True, True, True, True]),
    ]
    all_q = db.query(Question).order_by(Question.id).all()
    for weeks_ago, day_offset, q_indices, results in plan:
        for q_idx, is_correct in zip(q_indices, results):
            if q_idx >= len(all_q):
                continue
            q = all_q[q_idx]
            created = datetime.now() - timedelta(weeks=weeks_ago, days=day_offset)
            db.add(PracticeAnswer(
                session_id=session.id,
                question_id=q.id,
                user_answer=q.answer if is_correct else "（示例错误答案）",
                is_correct=is_correct,
                error_type=None if is_correct else "concept",
                created_at=created,
            ))
    # 补充微分示例作答，让学习报告覆盖微分薄弱项
    for stem in ("求函数 y = x³ - 2x 的微分 dy", "设 y = ln(1 + x²)，求微分 dy"):
        dq = db.query(Question).filter_by(stem=stem).first()
        if dq and not db.query(PracticeAnswer).filter_by(question_id=dq.id).first():
            db.add(PracticeAnswer(
                session_id=session.id, question_id=dq.id,
                user_answer="（示例错误答案）", is_correct=False, error_type="concept",
                created_at=datetime.now() - timedelta(days=1),
            ))
    db.commit()


def init():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        if db.query(Course).first():
            _seed_practice(db)
            print("已有课程数据，示例作答已按需补齐。")
            return

        school = School(name="示例大学")
        db.add(school)
        db.flush()

        course = Course(school_id=school.id, name="高等数学(上)", code="MATH101", credit=4.0)
        db.add(course)
        db.flush()

        ch1 = Chapter(course_id=course.id, title="极限与连续", order=1)
        ch2 = Chapter(course_id=course.id, title="导数与微分", order=2)
        ch3 = Chapter(course_id=course.id, title="不定积分", order=3)
        db.add_all([ch1, ch2, ch3])
        db.flush()

        kp1 = KnowledgePoint(chapter_id=ch1.id, title="极限的计算", importance=0.9, difficulty=0.6)
        kp2 = KnowledgePoint(chapter_id=ch1.id, title="无穷小比较", importance=0.6, difficulty=0.7)
        kp3 = KnowledgePoint(chapter_id=ch2.id, title="导数的定义", importance=0.8, difficulty=0.5)
        kp4 = KnowledgePoint(chapter_id=ch3.id, title="不定积分", importance=0.9, difficulty=0.7)
        kp5 = KnowledgePoint(chapter_id=ch2.id, title="微分计算", importance=0.7, difficulty=0.5)
        db.add_all([kp1, kp2, kp3, kp4, kp5])
        db.flush()

        db.add(Technique(
            kp_id=kp1.id, name="洛必达失效场景",
            scenario="0/0 型但导数比仍震荡",
            steps_md="1. 判断是否洛必达后仍未定式\n2. 改用泰勒展开到同阶",
            motto="洛必达不行就泰勒",
            counterexample_md="lim sin(x)/x 用洛必达可行；但 lim x·sin(1/x) 不适用。",
        ))

        # 示例真题（风格锚点）
        exam = PastExam(course_id=course.id, year=2023, term="期末", source="示例")
        db.add(exam)
        db.flush()
        db.add(Question(
            exam_id=exam.id, course_id=course.id, kp_ids=[kp1.id],
            type="short_answer", stem="求极限 lim(x→0)(tan x - sin x)/x³",
            answer="1/2",
            solution_md="tan x - sin x = sin x(1/cos x - 1) ≈ x·(x²/2)/x³ = 1/2",
            difficulty=3.0, source_type="official",
        ))
        db.add(Question(
            exam_id=exam.id, course_id=course.id, kp_ids=[kp2.id],
            type="choice",
            stem="当 x→0 时，下列哪个是 x² 的等价无穷小？",
            options={"A": "x - sin x", "B": "1 - cos x", "C": "ln(1+x²)", "D": "e^x - 1"},
            answer="B",
            solution_md="1-cos x ~ x²/2，与 x² 同阶。",
            difficulty=2.0, source_type="official",
        ))
        db.commit()
        _seed_practice(db)
        print("✅ 建表 + 示例数据完成。")
    finally:
        db.close()


if __name__ == "__main__":
    init()
