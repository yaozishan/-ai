"""建表 + 写入示例数据，方便快速体验。"""
from .database import Base, SessionLocal, engine
from .models import (
    Chapter, Course, KnowledgePoint, PastExam, Question, School, Technique,
)


def init():
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        if db.query(Course).first():
            print("已有数据，跳过。")
            return

        school = School(name="示例大学")
        db.add(school)
        db.flush()

        course = Course(school_id=school.id, name="高等数学(上)", code="MATH101", credit=4.0)
        db.add(course)
        db.flush()

        ch1 = Chapter(course_id=course.id, title="极限与连续", order=1)
        ch2 = Chapter(course_id=course.id, title="导数与微分", order=2)
        db.add_all([ch1, ch2])
        db.flush()

        kp1 = KnowledgePoint(chapter_id=ch1.id, title="极限的计算", importance=0.9, difficulty=0.6)
        kp2 = KnowledgePoint(chapter_id=ch1.id, title="无穷小比较", importance=0.6, difficulty=0.7)
        kp3 = KnowledgePoint(chapter_id=ch2.id, title="导数的定义", importance=0.8, difficulty=0.5)
        db.add_all([kp1, kp2, kp3])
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
        print("✅ 建表 + 示例数据完成。")
    finally:
        db.close()


if __name__ == "__main__":
    init()
