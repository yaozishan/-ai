"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import MathText from "@/components/math-text";

type Q = {
  id: number; course_id: number; kp_ids: number[]; type: string;
  stem: string; options: any; answer: string; solution_md: string | null;
  difficulty: number; source_type: string;
};

const TYPE_LABEL: Record<string, string> = {
  choice: "选择题", fill: "填空题", short_answer: "简答题", proof: "证明题",
};
const DIFF_COLOR = (d: number) =>
  d >= 4 ? "bg-red-100 text-red-700" : d >= 3 ? "bg-amber-100 text-amber-700" : "bg-emerald-100 text-emerald-700";
const DIFF_LABEL = (d: number) =>
  d >= 4 ? "挑战" : d >= 3 ? "模拟" : "巩固";

export default function ExamsPage() {
  const [questions, setQuestions] = useState<Q[]>([]);
  const [courseId, setCourseId] = useState(1);
  const [kpId, setKpId] = useState("");
  const [difficulty, setDifficulty] = useState(3);
  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(false);

  function load() {
    setLoading(true);
    let path = `/questions?course_id=${courseId}`;
    if (kpId) path += `&kp_id=${kpId}`;
    api.get<Q[]>(path).then((d) => { setQuestions(d); setLoading(false); }).catch(() => { setQuestions([]); setLoading(false); });
  }
  useEffect(() => { load(); }, []); // eslint-disable-line

  async function generate() {
    setMsg("🤖 AI 出题中…（需要配置 API key）");
    try {
      const created = await api.post<Q[]>("/questions/generate", {
        course_id: courseId,
        kp_ids: kpId ? [Number(kpId)] : [],
        difficulty, type: "short_answer", count: 1,
      });
      setQuestions((prev) => [...created, ...prev]);
      setMsg("✅ 生成完成");
    } catch (e) { setMsg(`❌ 失败：${e}（请确认已配置 AI API key 并安装 litellm）`); }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">✍️ 真题 & 模拟题</h1>
        <p className="text-slate-500 text-sm mt-1">难度对齐的 AI 出题 · 风格锚点 · 自校验</p>
      </header>

      {/* 工具栏 */}
      <div className="card p-5">
        <div className="flex gap-4 items-end flex-wrap">
          <label className="block">
            <span className="text-xs text-slate-400">课程 ID</span>
            <input type="number" value={courseId} onChange={(e) => setCourseId(Number(e.target.value))}
              className="mt-1 block w-20 border border-slate-300 rounded-lg px-2 py-1.5 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none" />
          </label>
          <label className="block">
            <span className="text-xs text-slate-400">知识点 ID（可选）</span>
            <input type="number" value={kpId} onChange={(e) => setKpId(e.target.value)}
              className="mt-1 block w-20 border border-slate-300 rounded-lg px-2 py-1.5 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none" />
          </label>
          <label className="block">
            <span className="text-xs text-slate-400">目标难度（1~5）</span>
            <input type="number" min={1} max={5} step={0.5} value={difficulty} onChange={(e) => setDifficulty(Number(e.target.value))}
              className="mt-1 block w-20 border border-slate-300 rounded-lg px-2 py-1.5 focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none" />
          </label>
          <button onClick={load} className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg text-sm font-medium hover:bg-slate-200 transition">
            🔄 刷新题库
          </button>
          <button onClick={generate} className="px-4 py-2 bg-gradient-to-r from-amber-500 to-orange-500 text-white rounded-lg text-sm font-medium hover:opacity-90 transition shadow">
            🤖 AI 出题
          </button>
        </div>
        {msg && <p className="mt-3 text-sm text-slate-500">{msg}</p>}
      </div>

      {/* 题目列表 */}
      {loading ? (
        <p className="text-slate-400">加载中…</p>
      ) : questions.length === 0 ? (
        <div className="card p-10 text-center text-slate-400">📝 暂无题目，点上方"🤖 AI 出题"生成一道试试</div>
      ) : (
        <div className="space-y-4">
          <p className="text-sm text-slate-500">共 {questions.length} 道题</p>
          {questions.map((q) => (
            <div key={q.id} className="card p-5">
              <div className="flex justify-between items-center text-xs">
                <div className="flex gap-2">
                  <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-600">#{q.id}</span>
                  <span className="px-2 py-0.5 rounded bg-indigo-50 text-indigo-600">{TYPE_LABEL[q.type] || q.type}</span>
                  <span className={`px-2 py-0.5 rounded ${DIFF_COLOR(q.difficulty)}`}>{DIFF_LABEL(q.difficulty)} {q.difficulty}</span>
                  {q.source_type === "ai_generated" && <span className="px-2 py-0.5 rounded bg-violet-50 text-violet-600">AI 生成</span>}
                  {q.source_type === "official" && <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-600">真题</span>}
                </div>
              </div>
              <p className="mt-3 font-medium leading-relaxed"><MathText text={q.stem} className="inline" /></p>
              {q.options && (
                <ul className="mt-2 space-y-1 text-sm text-slate-700">
                  {Object.entries(q.options).map(([k, v]) => (
                    <li key={k} className="flex gap-2"><span className="font-medium">{k}.</span> <MathText text={String(v)} className="inline" /></li>
                  ))}
                </ul>
              )}
              <details className="mt-3">
                <summary className="cursor-pointer text-sm text-indigo-600 font-medium">查看答案与解析 →</summary>
                <div className="mt-2 p-3 bg-emerald-50 rounded-lg">
                  <p className="text-sm"><b className="text-emerald-700">✅ 答案：</b><MathText text={q.answer} className="inline" /></p>
                  {q.solution_md && <MathText text={q.solution_md} className="text-sm text-slate-700 mt-2" />}
                </div>
              </details>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
