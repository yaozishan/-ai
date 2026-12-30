"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import MathText from "@/components/math-text";

type Course = { id: number; name: string; code: string | null };
type Chapter = { id: number; title: string; order: number };
type KP = { id: number; title: string; card_md: string | null; importance: number; difficulty: number };

const TAG = (imp: number, diff: number) => {
  if (imp >= 0.7 && diff >= 0.7) return { t: "🔥 重点难点", c: "bg-red-100 text-red-700" };
  if (imp >= 0.7) return { t: "⭐ 必考重点", c: "bg-amber-100 text-amber-700" };
  if (diff >= 0.7) return { t: "⚠️ 难但少考", c: "bg-orange-100 text-orange-700" };
  return { t: "常规", c: "bg-slate-100 text-slate-600" };
};

export default function KnowledgePage() {
  const [courses, setCourses] = useState<Course[]>([]);
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [kps, setKps] = useState<KP[]>([]);
  const [courseId, setCourseId] = useState<number | null>(null);
  const [chapterId, setChapterId] = useState<number | null>(null);
  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState("");

  useEffect(() => {
    api.get<Course[]>("/knowledge/courses").then((d) => { setCourses(d); setLoading(false); })
      .catch((e) => { setErr(String(e)); setLoading(false); });
  }, []);

  function pickCourse(id: number) {
    setCourseId(id); setChapterId(null); setKps([]);
    api.get<Chapter[]>(`/knowledge/courses/${id}/chapters`).then(setChapters).catch(() => {});
  }
  function pickChapter(id: number) {
    setChapterId(id);
    api.get<KP[]>(`/knowledge/chapters/${id}/knowledge-points`).then(setKps).catch(() => {});
  }
  async function genCard(kpId: number) {
    setMsg("🤖 AI 生成中…");
    try {
      const kp = await api.post<KP>(`/knowledge/knowledge-points/${kpId}/generate-card`, {});
      setKps((prev) => prev.map((k) => (k.id === kpId ? kp : k)));
      setMsg("✅ 生成完成");
    } catch (e) { setMsg(`❌ 失败：${e}（请确认已配置 AI API key 并安装 litellm）`); }
  }

  if (loading) return <p className="text-slate-400">加载中…</p>;
  if (err) return <div className="card p-6 text-red-600">⚠️ 无法连接后端：{err}<br />请确认后端已启动（http://localhost:8000）</div>;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">📖 知识点总结</h1>
        <p className="text-slate-500 text-sm mt-1">重难点地图 · 知识卡片 · 解题技巧 · 易错点</p>
      </header>

      {/* 课程选择 */}
      <div className="card p-4">
        <p className="text-xs text-slate-400 mb-2">选择课程</p>
        <div className="flex gap-2 flex-wrap">
          {courses.length === 0 && <span className="text-slate-400 text-sm">暂无课程，请先运行 python -m app.init_db</span>}
          {courses.map((c) => (
            <button key={c.id} onClick={() => pickCourse(c.id)}
              className={`px-4 py-2 rounded-xl text-sm font-medium transition ${
                courseId === c.id ? "bg-indigo-600 text-white shadow" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}>
              {c.name}
            </button>
          ))}
        </div>
      </div>

      {/* 章节选择 */}
      {chapters.length > 0 && (
        <div className="card p-4">
          <p className="text-xs text-slate-400 mb-2">选择章节</p>
          <div className="flex gap-2 flex-wrap">
            {chapters.map((c) => (
              <button key={c.id} onClick={() => pickChapter(c.id)}
                className={`px-3 py-1.5 rounded-lg text-sm transition ${
                  chapterId === c.id ? "bg-violet-600 text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}>
                {c.title}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* 知识点卡片 */}
      {kps.length > 0 && (
        <div className="space-y-4">
          <p className="text-sm text-slate-500">共 {kps.length} 个知识点</p>
          {kps.map((k) => {
            const tag = TAG(k.importance, k.difficulty);
            return (
              <div key={k.id} className="card p-5">
                <div className="flex items-start justify-between gap-4">
                  <h3 className="font-bold text-lg">{k.title}</h3>
                  <span className={`px-2.5 py-1 rounded-full text-xs font-medium shrink-0 ${tag.c}`}>{tag.t}</span>
                </div>
                <div className="mt-2 flex gap-4 text-xs text-slate-500">
                  <span>重点度 <b className="text-indigo-600">{Math.round(k.importance * 100)}%</b></span>
                  <span>难度 <b className="text-rose-600">{Math.round(k.difficulty * 100)}%</b></span>
                </div>
                {k.card_md ? (
                  <div className="mt-4 prose prose-sm max-w-none">
                    <MathText text={k.card_md} className="text-sm text-slate-700 bg-slate-50 p-4 rounded-xl" />
                  </div>
                ) : (
                  <button onClick={() => genCard(k.id)}
                    className="mt-4 px-4 py-2 bg-gradient-to-r from-indigo-500 to-violet-500 text-white rounded-lg text-sm font-medium hover:opacity-90 transition">
                    🤖 AI 生成知识卡片
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}

      {kps.length === 0 && chapters.length > 0 && (
        <div className="card p-10 text-center text-slate-400">👆 请选择一个章节查看知识点</div>
      )}
      {msg && <p className="text-sm text-slate-500">{msg}</p>}
    </div>
  );
}
