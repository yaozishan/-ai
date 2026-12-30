"use client";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import ImageCropper from "@/components/image-cropper";
import MathText from "@/components/math-text";

type Question = {
  id: number;
  course_id: number;
  kp_ids: number[];
  stem: string;
  options: Record<string, string> | null;
  answer: string;
  solution_md: string | null;
  difficulty: number;
  source_type: string;
};
type Mistake = { question_id: number; stem: string };
type Variant = Question & { source_type: string };
type VariantsResponse = {
  mode: string;
  note: string;
  base_question: string;
  knowledge_point: string | null;
  variants: Variant[];
};
type Grade = { is_correct: boolean; ai_feedback: string | null; user_answer?: string };
type PhotoTaskStart = { task_id: string; status: string; message: string };
type PhotoTaskStatus = {
  task_id: string;
  status: "pending" | "done" | "error";
  result?: { id: number; question_id: number; user_answer: string; is_correct: boolean; ai_feedback: string | null };
  error?: string;
};

export default function VariantsPage() {
  const [pool, setPool] = useState<Question[]>([]);
  const [baseId, setBaseId] = useState<number | null>(null);
  const [count, setCount] = useState(2);
  const [variants, setVariants] = useState<Variant[]>([]);
  const [mode, setMode] = useState<string>("");
  const [note, setNote] = useState("");
  const [knowledgePoint, setKnowledgePoint] = useState<string | null>(null);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [grades, setGrades] = useState<Record<number, Grade>>({});
  const [loading, setLoading] = useState(false);
  const [photoFor, setPhotoFor] = useState<number | null>(null);
  const [photoSubmitting, setPhotoSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [pickerOpen, setPickerOpen] = useState(false);
  const [pickerQuery, setPickerQuery] = useState("");
  const pickerRef = useRef<HTMLDivElement>(null);

  async function loadPool(keepSelection: boolean, preselect = 0) {
    try {
      const [mistakes, questions] = await Promise.all([
        api.get<Mistake[]>("/practice/mistakes"),
        api.get<Question[]>("/questions"),
      ]);
      const mistakeIds = new Set(mistakes.map((m) => m.question_id));
      // 拍照录入的题排最前（最新录入优先），其次错题，最后其余题库题
      const merged = [...questions].sort((a, b) => {
        const byUpload = Number(b.source_type === "upload") - Number(a.source_type === "upload");
        if (byUpload) return byUpload;
        const byMistake = Number(mistakeIds.has(b.id)) - Number(mistakeIds.has(a.id));
        if (byMistake) return byMistake;
        return b.id - a.id;
      });
      setPool(merged);
      setBaseId((prev) => {
        if (preselect && merged.some((q) => q.id === preselect)) return preselect;
        if (keepSelection && prev && merged.some((q) => q.id === prev)) return prev;
        return merged[0]?.id ?? null;
      });
    } catch (e) {
      setError(`加载题库失败：${e}`);
    }
  }

  useEffect(() => {
    const preselect = Number(new URLSearchParams(window.location.search).get("question_id") || 0);
    loadPool(false, preselect);
  }, []);

  useEffect(() => {
    function onDown(e: MouseEvent) {
      if (pickerRef.current && !pickerRef.current.contains(e.target as Node)) setPickerOpen(false);
    }
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, []);

  async function generate(n: number) {
    if (!baseId) return;
    setError("");
    setLoading(true);
    try {
      const r = await api.post<VariantsResponse>("/analysis/variants", { question_id: baseId, count: n });
      setMode(r.mode);
      setNote(r.note);
      setKnowledgePoint(r.knowledge_point);
      setVariants((prev) => {
        const seen = new Set(prev.map((v) => v.id));
        return [...prev, ...r.variants.filter((v) => !seen.has(v.id))];
      });
    } catch (e) {
      setError(`生成失败：${e}`);
    } finally {
      setLoading(false);
    }
  }

  const fallbackCourseId = () => pool.find((q) => q.id === baseId)?.course_id ?? 1;

  async function submit(v: Variant) {
    setError("");
    try {
      const r = await api.post<Grade>("/practice/answer", {
        question_id: v.id,
        user_answer: answers[v.id] || "",
        course_id: v.course_id ?? fallbackCourseId(),
      });
      setGrades((prev) => ({ ...prev, [v.id]: { is_correct: r.is_correct, ai_feedback: r.ai_feedback } }));
    } catch (e) {
      setError(`判分失败：${e}`);
    }
  }

  async function submitPhoto(v: Variant, file: File) {
    setError("");
    setPhotoSubmitting(true);
    try {
      const fd = new FormData();
      fd.append("question_id", String(v.id));
      fd.append("course_id", String(v.course_id ?? fallbackCourseId()));
      fd.append("image", file);
      const started = await api.upload<PhotoTaskStart>("/practice/answer-image", fd);
      for (let i = 0; i < 80; i++) {
        const t = await api.get<PhotoTaskStatus>(`/practice/tasks/${started.task_id}`);
        if (t.status === "done" && t.result) {
          setGrades((prev) => ({
            ...prev,
            [v.id]: {
              is_correct: t.result!.is_correct,
              ai_feedback: t.result!.ai_feedback,
              user_answer: t.result!.user_answer,
            },
          }));
          setPhotoFor(null);
          return;
        }
        if (t.status === "error") {
          setError(t.error || "拍照判分失败，请重试");
          return;
        }
        await new Promise((r) => setTimeout(r, 3000));
      }
      setError("判分耗时较长，请稍后重试");
    } catch (e) {
      setError(`拍照判分失败：${e}`);
    } finally {
      setPhotoSubmitting(false);
    }
  }

  const base = pool.find((q) => q.id === baseId);
  const kw = pickerQuery.trim().toLowerCase();
  const filteredPool = kw
    ? pool.filter((q) => String(q.id).includes(kw) || q.stem.toLowerCase().includes(kw))
    : pool;
  const answered = Object.keys(grades).length;
  const correct = Object.values(grades).filter((g) => g.is_correct).length;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">🔁 举一反三 / 相似题推荐</h1>
        <p className="text-slate-500 text-sm mt-1">根据当前错题，AI 生成 1-3 道同知识点变式题，「再做一题」检验是否真正掌握</p>
      </header>

      {/* 选择当前错题 */}
      <div className={`card relative p-5 space-y-4 ${pickerOpen ? "z-40" : "z-20"}`}>
        <div className="flex flex-wrap items-end gap-4">
          <div className="relative flex-1 min-w-64" ref={pickerRef}>
            <span className="text-xs text-slate-500">当前错题 / 原题</span>
            <button type="button" onClick={() => { setPickerOpen((o) => !o); setPickerQuery(""); }}
              className="mt-1 w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white text-left flex items-center gap-2 hover:border-indigo-400 outline-none focus:border-indigo-500">
              <span className="flex-1 min-w-0 truncate">
                {base ? (
                  <><span className="text-slate-400 mr-1">#{base.id}</span><MathText text={base.stem.slice(0, 80)} className="inline" /></>
                ) : <span className="text-slate-400">请选择一道错题</span>}
              </span>
              <span className="text-slate-400 text-xs">▾</span>
            </button>
            {pickerOpen && (
              <div className="absolute z-50 mt-1 w-full bg-white border border-slate-200 rounded-xl shadow-xl overflow-hidden">
                <div className="p-2 border-b border-slate-100">
                  <input autoFocus value={pickerQuery} onChange={(e) => setPickerQuery(e.target.value)}
                    placeholder="搜索编号或题干关键词…"
                    className="w-full border border-slate-200 rounded-lg px-2.5 py-1.5 text-xs outline-none focus:border-indigo-400" />
                </div>
                <div className="max-h-72 overflow-y-auto divide-y divide-slate-50">
                  {filteredPool.map((q) => (
                    <button type="button" key={q.id}
                      onClick={() => {
                        setBaseId(q.id); setPickerOpen(false); setVariants([]);
                        setGrades({}); setAnswers({}); setNote(""); setError("");
                      }}
                      className={`w-full text-left px-3 py-2 text-xs hover:bg-indigo-50 ${q.id === baseId ? "bg-indigo-50 text-indigo-700" : "text-slate-700"}`}>
                      <span className="text-slate-400 mr-1">#{q.id}</span>
                      <MathText text={q.stem.slice(0, 120)} className="inline" />
                    </button>
                  ))}
                  {filteredPool.length === 0 && <p className="p-3 text-xs text-slate-400">没有匹配的题目</p>}
                </div>
              </div>
            )}
          </div>
          <button type="button" onClick={() => loadPool(true)} title="拍照录题后点此同步最新错题"
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm text-slate-600 hover:border-indigo-400 hover:text-indigo-600">
            🔄 刷新题库
          </button>
          <label className="block">
            <span className="text-xs text-slate-500">生成数量</span>
            <select value={count} onChange={(e) => setCount(Number(e.target.value))}
              className="mt-1 block border border-slate-300 rounded-lg px-3 py-2 text-sm outline-none focus:border-indigo-500">
              <option value={1}>1 道</option>
              <option value={2}>2 道</option>
              <option value={3}>3 道</option>
            </select>
          </label>
          <button onClick={() => generate(count)} disabled={loading || !baseId}
            className="px-5 py-2 bg-gradient-to-r from-amber-500 to-orange-500 text-white rounded-lg text-sm font-medium hover:opacity-90 disabled:opacity-50 shadow">
            {loading ? "⏳ 生成中…" : "✨ 生成相似题"}
          </button>
        </div>
        {base && (
          <div className="bg-slate-50 rounded-lg p-3 text-sm space-y-1">
            <div>
              <span className="text-xs font-medium text-slate-400">原题：</span>
              <MathText text={base.stem} className="inline text-slate-700" />
            </div>
            {base.answer && (
              <div className="text-xs text-emerald-600">
                参考答案：<MathText text={base.answer} className="inline" />
              </div>
            )}
          </div>
        )}
        {note && (
          <p className="text-xs text-slate-500">
            <span className={`px-2 py-0.5 rounded mr-2 ${mode === "ai" ? "bg-violet-100 text-violet-700" : "bg-slate-200 text-slate-600"}`}>
              {mode === "ai" ? "AI 生成" : "题库相似题"}
            </span>
            {note}{knowledgePoint ? ` · 核心知识点：${knowledgePoint}` : ""}
          </p>
        )}
        {error && <p className="text-sm text-rose-600 bg-rose-50 rounded-lg px-3 py-2">{error}</p>}
      </div>

      {/* 本次练习统计 */}
      {variants.length > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex gap-4 text-sm text-slate-500">
            <span>变式题 <b className="text-slate-800">{variants.length}</b> 道</span>
            <span>已作答 <b className="text-indigo-600">{answered}</b> 道</span>
            <span>答对 <b className="text-emerald-600">{correct}</b> 道</span>
          </div>
          <button onClick={() => generate(1)} disabled={loading}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 shadow">
            ➕ 再做一题
          </button>
        </div>
      )}

      {variants.length === 0 ? (
        <div className="card p-12 text-center text-slate-400">
          <p className="text-4xl mb-3">🔁</p>
          <p>先选择一道错题，点击「✨ 生成相似题」开始举一反三</p>
          <p className="text-xs mt-2">配置 LLM_API_KEY 后由 AI 生成定制变式题；未配置时从题库推荐同知识点题目</p>
        </div>
      ) : (
        <div className="space-y-4">
          {variants.map((v, i) => {
            const g = grades[v.id];
            return (
              <div key={v.id} className="card p-5 space-y-3">
                <div className="flex flex-wrap items-center gap-2 text-xs">
                  <span className="px-2 py-0.5 rounded bg-indigo-50 text-indigo-600 font-medium">变式题 {i + 1}</span>
                  <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-600">#{v.id}</span>
                  <span className={`px-2 py-0.5 rounded ${v.source_type === "ai_generated" ? "bg-violet-50 text-violet-600" : "bg-emerald-50 text-emerald-600"}`}>
                    {v.source_type === "ai_generated" ? "AI 变式" : "相似题"}
                  </span>
                </div>
                <MathText text={v.stem} className="font-medium leading-relaxed" />
                {v.options && (
                  <ul className="space-y-1 text-sm text-slate-700">
                    {Object.entries(v.options).map(([k, val]) => (
                      <li key={k} className="flex gap-2"><span className="font-medium">{k}.</span> <MathText text={String(val)} className="inline" /></li>
                    ))}
                  </ul>
                )}
                <div className="flex flex-wrap gap-2 items-center">
                  <input value={answers[v.id] || ""} onChange={(e) => setAnswers((p) => ({ ...p, [v.id]: e.target.value }))}
                    placeholder="输入你的答案，或拍照作答"
                    className="flex-1 min-w-40 border border-slate-300 rounded-lg px-3 py-2 text-sm outline-none focus:border-indigo-500" />
                  <button onClick={() => submit(v)}
                    className="px-4 py-2 bg-slate-800 text-white rounded-lg text-sm font-medium hover:bg-slate-700">
                    提交作答
                  </button>
                  <button type="button" onClick={() => setPhotoFor(photoFor === v.id ? null : v.id)}
                    className="px-4 py-2 bg-indigo-50 text-indigo-700 rounded-lg text-sm font-medium hover:bg-indigo-100">
                    📷 拍照作答
                  </button>
                </div>
                {photoFor === v.id && (
                  <ImageCropper onSubmit={(file) => submitPhoto(v, file)}
                    onCancel={() => setPhotoFor(null)} submitting={photoSubmitting} />
                )}
                {photoSubmitting && photoFor === v.id && (
                  <p className="text-xs text-indigo-700 bg-indigo-50 rounded-lg px-3 py-2">
                    ⏳ 已提交手写答案，AI 正在识别并判分…（免费模型偶尔排队，请稍候）
                  </p>
                )}
                {g && (
                  <div className={`rounded-lg p-3 text-sm ${g.is_correct ? "bg-emerald-50" : "bg-rose-50"}`}>
                    <p className={`font-medium ${g.is_correct ? "text-emerald-700" : "text-rose-700"}`}>
                      {g.is_correct ? "✅ 掌握得不错！" : "❌ 再复盘一下"}
                    </p>
                    {g.user_answer && (
                      <div className="text-xs text-slate-600 mt-1">
                        📷 识别到的手写答案：<MathText text={g.user_answer} className="inline" />
                      </div>
                    )}
                    {g.ai_feedback && <MathText text={g.ai_feedback} className="text-xs text-slate-600 mt-1" />}
                    <details className="mt-2">
                      <summary className="cursor-pointer text-xs text-indigo-600 font-medium">查看答案与解析 →</summary>
                      <div className="mt-1 text-sm text-emerald-700">答案：<MathText text={v.answer} className="inline" /></div>
                      {v.solution_md && <MathText text={v.solution_md} className="text-xs text-slate-600 mt-1" />}
                    </details>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
