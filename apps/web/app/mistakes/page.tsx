"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import MathText from "@/components/math-text";

type Mistake = {
  answer_id: number; question_id: number; stem: string; user_answer: string;
  correct_answer: string; error_type: string | null; ai_root_cause: string | null;
  kp_ids: number[]; created_at: string;
};

export default function MistakesPage() {
  const [mistakes, setMistakes] = useState<Mistake[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<Mistake[]>("/practice/mistakes").then((d) => { setMistakes(d); setLoading(false); }).catch(() => setLoading(false));
  }, []);

  // 按知识点聚类
  const byKp: Record<number, Mistake[]> = {};
  for (const m of mistakes) for (const k of m.kp_ids) (byKp[k] ||= []).push(m);
  const kpEntries = Object.entries(byKp);

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">📋 历史错题</h1>
        <p className="text-slate-500 text-sm mt-1">所有复盘过的错题都会归档在这里</p>
      </header>

      {loading ? (
        <p className="text-slate-400">加载中…</p>
      ) : mistakes.length === 0 ? (
        <div className="card p-12 text-center">
          <p className="text-5xl mb-4">🎉</p>
          <p className="text-slate-500 font-medium">还没有复盘过错题</p>
          <p className="text-slate-400 text-sm mt-2">回到首页输入一道错题，AI 会帮你分析并自动归档到这里</p>
        </div>
      ) : (
        <>
          {/* 统计条 */}
          <div className="grid grid-cols-3 gap-4">
            <div className="card p-4 text-center">
              <p className="text-3xl font-bold text-rose-600">{mistakes.length}</p>
              <p className="text-xs text-slate-500 mt-1">总错题数</p>
            </div>
            <div className="card p-4 text-center">
              <p className="text-3xl font-bold text-amber-600">{kpEntries.length}</p>
              <p className="text-xs text-slate-500 mt-1">薄弱知识点</p>
            </div>
            <div className="card p-4 text-center">
              <p className="text-3xl font-bold text-emerald-600">{Math.round((1 - kpEntries.length / 10) * 100)}%</p>
              <p className="text-xs text-slate-500 mt-1">掌握度估算</p>
            </div>
          </div>

          {/* 按知识点聚类 */}
          <div className="space-y-4">
            {kpEntries.map(([kp, list]) => (
              <div key={kp} className="card p-5">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold flex items-center gap-2">
                    <span className="w-7 h-7 rounded-lg bg-rose-100 text-rose-600 flex items-center justify-center text-sm">📚</span>
                    知识点 #{kp}
                  </h3>
                  <span className="px-2.5 py-1 rounded-full text-xs bg-rose-50 text-rose-600 font-medium">{list.length} 道错题</span>
                </div>
                <div className="mt-4 space-y-3">
                  {list.map((m) => (
                    <div key={m.answer_id} className="border-l-2 border-rose-200 pl-4 py-1">
                      <p className="text-sm font-medium"><MathText text={m.stem} className="inline" /></p>
                      <div className="mt-1 flex gap-4 text-xs">
                        <span className="text-rose-600">❌ 你的答案：<MathText text={m.user_answer} className="inline" /></span>
                        <span className="text-emerald-600">✅ 正确：<MathText text={m.correct_answer} className="inline" /></span>
                      </div>
                      {m.ai_root_cause && (
                        <p className="mt-1 text-xs text-slate-500 bg-slate-50 rounded px-2 py-1">🔍 根因：<MathText text={m.ai_root_cause} className="inline" /></p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
