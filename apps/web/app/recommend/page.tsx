"use client";
import { useState } from "react";

const QUICK_KEYWORDS = ["高等数学", "不定积分", "极限的计算", "线性代数", "概率论与数理统计"];

export default function RecommendPage() {
  const [keyword, setKeyword] = useState("");

  function openBili(q: string) {
    const kw = q.trim();
    if (!kw) return;
    const url = `https://search.bilibili.com/all?keyword=${encodeURIComponent(kw)}`;
    const win = window.open(url, "_blank", "noopener,noreferrer");
    if (!win) {
      window.location.href = url;
    }
  }

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">🎬 课程推荐</h1>
        <p className="text-slate-500 text-sm mt-1">输入想学的内容，直接打开 B 站搜索结果页</p>
      </header>

      <div className="card p-6 space-y-5 max-w-2xl">
        <div className="flex flex-wrap gap-3">
          <input
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            onKeyDown={(e) => { if (e.key === "Enter") openBili(keyword); }}
            placeholder="输入知识点或课程关键词，如：不定积分、洛必达法则"
            className="flex-1 min-w-56 border border-slate-300 rounded-lg px-4 py-2.5 text-sm outline-none focus:border-rose-500 focus:ring-1 focus:ring-rose-500"
          />
          <button
            onClick={() => openBili(keyword)}
            disabled={!keyword.trim()}
            className="px-5 py-2.5 bg-gradient-to-r from-rose-500 to-red-500 text-white rounded-lg text-sm font-medium hover:opacity-90 disabled:opacity-50 shadow"
          >
            🔍 去 B 站搜索
          </button>
        </div>

        <div className="space-y-2">
          <p className="text-xs text-slate-400">快捷搜索：</p>
          <div className="flex flex-wrap gap-2">
            {QUICK_KEYWORDS.map((kw) => (
              <button
                key={kw}
                onClick={() => { setKeyword(kw); openBili(kw); }}
                className="px-3 py-1.5 rounded-full text-xs bg-rose-50 text-rose-600 hover:bg-rose-100 transition"
              >
                {kw}
              </button>
            ))}
          </div>
        </div>

        <p className="text-xs text-slate-400">
          点击后会在新标签页打开 B 站搜索结果，可直接按播放量、时长、更新日期筛选讲解视频。
        </p>
      </div>
    </div>
  );
}
