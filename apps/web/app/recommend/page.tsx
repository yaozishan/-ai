"use client";
import { useState } from "react";
import { api } from "@/lib/api";

type R = { bvid: string; title: string; up_name: string | null; duration: number | null; reason: string | null; url: string; cover_url?: string | null };

export default function RecommendPage() {
  const [courseId, setCourseId] = useState(1);
  const [kpTitle, setKpTitle] = useState("极限的计算");
  const [results, setResults] = useState<R[]>([]);
  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(false);

  async function search() {
    setLoading(true); setMsg("🔍 搜索 B 站中…"); setResults([]);
    try {
      const r = await api.post<R[]>("/recommend/search", {
        course_id: courseId, kp_id: null, user_level: "basic", topk: 6,
      });
      setResults(r); setMsg(r.length === 0 ? "未找到相关视频" : "");
    } catch (e) { setMsg(`❌ 失败：${e}（B 站搜索需要联网）`); }
    setLoading(false);
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">🎬 推荐课程</h1>
        <p className="text-slate-500 text-sm mt-1">B 站学习资源搜索 · 多维度排序 · 一键补课</p>
      </header>

      <div className="card p-5">
        <div className="flex gap-4 items-end flex-wrap">
          <label className="block">
            <span className="text-xs text-slate-400">课程 ID</span>
            <input type="number" value={courseId} onChange={(e) => setCourseId(Number(e.target.value))}
              className="mt-1 block w-20 border border-slate-300 rounded-lg px-2 py-1.5 focus:border-rose-500 focus:ring-1 focus:ring-rose-500 outline-none" />
          </label>
          <label className="block">
            <span className="text-xs text-slate-400">知识点标题</span>
            <input value={kpTitle} onChange={(e) => setKpTitle(e.target.value)}
              className="mt-1 block w-48 border border-slate-300 rounded-lg px-2 py-1.5 focus:border-rose-500 focus:ring-1 focus:ring-rose-500 outline-none" />
          </label>
          <button onClick={search} className="px-4 py-2 bg-gradient-to-r from-rose-500 to-red-500 text-white rounded-lg text-sm font-medium hover:opacity-90 transition shadow">
            🔍 搜索推荐
          </button>
        </div>
        {msg && <p className="mt-3 text-sm text-slate-500">{msg}</p>}
      </div>

      {loading ? (
        <div className="card p-10 text-center text-slate-400">🔍 搜索中…</div>
      ) : results.length === 0 ? (
        <div className="card p-10 text-center text-slate-400">
          <p className="text-4xl mb-3">📺</p>
          <p>点击上方"🔍 搜索推荐"，从 B 站拉取相关讲解视频</p>
          <p className="text-xs mt-2">提示：此功能需要联网，无需 AI key</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {results.map((r) => (
            <a key={r.bvid} href={r.url} target="_blank" rel="noopener"
              className="card p-4 hover:shadow-md hover:border-rose-300 transition group">
              <div className="flex gap-3">
                {r.cover_url && (
                  <img src={r.cover_url} alt="" className="w-28 h-20 object-cover rounded-lg shrink-0 bg-slate-100" />
                )}
                <div className="min-w-0 flex-1">
                  <h3 className="font-medium text-sm leading-snug line-clamp-2 group-hover:text-rose-600 transition">{r.title}</h3>
                  <p className="mt-1 text-xs text-slate-500">UP: {r.up_name || "未知"}{r.duration ? ` · ${Math.round(r.duration / 60)}分钟` : ""}</p>
                </div>
              </div>
              {r.reason && (
                <p className="mt-2 text-xs text-rose-600 bg-rose-50 rounded-lg px-2 py-1">💡 {r.reason}</p>
              )}
              <p className="mt-2 text-xs text-slate-400 group-hover:text-rose-500 transition">在 B 站打开 →</p>
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
