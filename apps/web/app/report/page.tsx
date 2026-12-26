"use client";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { withShare } from "@/lib/share";

type Summary = {
  generated_at: string;
  totals: { total_answers: number; total_mistakes: number; accuracy: number; weak_kp_count: number };
  weekly: { week_start: string; label: string; mistakes: number; total: number; accuracy: number }[];
  weak_points: { kp_id: number; title: string; mistakes: number }[];
};

export default function ReportPage() {
  const [data, setData] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState("");
  const [showText, setShowText] = useState("");

  useEffect(() => {
    api.get<Summary>("/reports/summary")
      .then((d) => { setData(d); setLoading(false); })
      .catch((e) => { setError(`加载报告失败：${e}`); setLoading(false); });
  }, []);

  function shareText() {
    if (!data) return "";
    const t = data.totals;
    const lines = [
      "# 错题复盘 · 学习报告",
      `生成时间：${data.generated_at}`,
      "",
      `累计作答 ${t.total_answers} 道 · 错题 ${t.total_mistakes} 道 · 正确率 ${t.accuracy}% · 薄弱知识点 ${t.weak_kp_count} 个`,
      "",
      "## 每周错题与正确率",
      ...data.weekly.map((w) => `- ${w.label}：错题 ${w.mistakes} 道 / 作答 ${w.total} 道 / 正确率 ${w.accuracy}%`),
      "",
      "## 薄弱知识点排行",
      ...(data.weak_points.length
        ? data.weak_points.map((k, i) => `${i + 1}. ${k.title}（${k.mistakes} 道错题）`)
        : ["暂无"]),
      "",
      "复习建议：优先复盘高频错题知识点，配合「举一反三」变式题检验掌握程度。",
    ];
    return lines.join("\n");
  }

  async function copyShare() {
    const text = shareText();
    setShowText(text);
    try {
      await navigator.clipboard.writeText(text);
      setCopied("✅ 复习报告已复制，可直接粘贴分享给同学或老师");
    } catch {
      setCopied("已生成报告文本，可在下方手动复制分享");
    }
  }

  if (loading) return <div className="card p-10 text-center text-slate-400">📊 正在生成学习报告…</div>;
  if (error || !data) return <div className="card p-10 text-center text-rose-500">{error || "暂无数据"}</div>;

  const t = data.totals;
  const maxMistakes = Math.max(1, ...data.weekly.map((w) => w.mistakes));
  const maxKp = Math.max(1, ...data.weak_points.map((k) => k.mistakes));

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">📊 学习报告</h1>
          <p className="text-slate-500 text-sm mt-1">每周错题数量、正确率变化、薄弱知识点排行 · 生成时间 {data.generated_at}</p>
        </div>
        <div className="flex gap-2 flex-wrap">
          <button onClick={copyShare}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700 shadow">
            🔗 生成可分享报告
          </button>
          <a href={withShare("/api/reports/pdf")} target="_blank" rel="noopener"
            className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg text-sm font-medium hover:bg-slate-200">
            📄 导出 PDF
          </a>
        </div>
      </header>

      {copied && <p className="text-sm text-emerald-700 bg-emerald-50 rounded-lg px-3 py-2">{copied}</p>}

      {/* 总览指标 */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { label: "累计作答", value: t.total_answers, color: "text-indigo-600" },
          { label: "累计错题", value: t.total_mistakes, color: "text-rose-600" },
          { label: "总体正确率", value: `${t.accuracy}%`, color: "text-emerald-600" },
          { label: "薄弱知识点", value: t.weak_kp_count, color: "text-amber-600" },
        ].map((m) => (
          <div key={m.label} className="card p-5 text-center">
            <p className={`text-3xl font-bold ${m.color}`}>{m.value}</p>
            <p className="text-xs text-slate-500 mt-1">{m.label}</p>
          </div>
        ))}
      </div>

      {/* 每周趋势 */}
      <div className="card p-6 space-y-5">
        <h2 className="font-bold text-base">每周错题数量与正确率变化</h2>
        <div className="grid grid-cols-4 sm:grid-cols-8 gap-3 items-end">
          {data.weekly.map((w) => (
            <div key={w.week_start} className="flex flex-col items-center gap-1">
              <span className="text-xs font-medium text-rose-600">{w.mistakes}</span>
              <div className="w-full h-32 bg-slate-100 rounded-lg flex items-end overflow-hidden">
                <div className="w-full bg-gradient-to-t from-rose-400 to-rose-300 rounded-t-lg transition-all"
                  style={{ height: `${Math.max(w.mistakes ? 8 : 0, (w.mistakes / maxMistakes) * 100)}%` }} />
              </div>
              <span className="text-[11px] text-slate-500 whitespace-nowrap">{w.label}</span>
              <span className="text-[11px] text-emerald-600">{w.total ? `${w.accuracy}%` : "—"}</span>
            </div>
          ))}
        </div>
        <p className="text-xs text-slate-400">柱高表示每周错题数，下方绿色百分比为该周正确率</p>
      </div>

      {/* 薄弱知识点排行 */}
      <div className="card p-6 space-y-4">
        <h2 className="font-bold text-base">薄弱知识点排行</h2>
        {data.weak_points.length === 0 ? (
          <p className="text-sm text-slate-400 py-6 text-center">暂无错题知识点统计，去「拍照录题」或「举一反三」试试吧</p>
        ) : (
          <div className="space-y-3">
            {data.weak_points.map((k, i) => (
              <div key={k.kp_id} className="flex items-center gap-3">
                <span className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${
                  i === 0 ? "bg-rose-100 text-rose-600" : i === 1 ? "bg-amber-100 text-amber-600" : "bg-slate-100 text-slate-600"
                }`}>{i + 1}</span>
                <div className="flex-1 min-w-0">
                  <div className="flex justify-between text-sm mb-1">
                    <span className="truncate font-medium">{k.title}</span>
                    <span className="text-xs text-rose-600 shrink-0 ml-2">{k.mistakes} 道错题</span>
                  </div>
                  <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                    <div className="h-full bg-gradient-to-r from-rose-400 to-orange-400 rounded-full"
                      style={{ width: `${(k.mistakes / maxKp) * 100}%` }} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showText && (
        <details className="card p-5" open>
          <summary className="cursor-pointer text-sm font-medium text-slate-600">可分享的复习报告文本</summary>
          <textarea readOnly value={showText} rows={10}
            className="mt-3 w-full border border-slate-200 rounded-lg p-3 text-xs font-mono text-slate-700 bg-slate-50" />
        </details>
      )}
    </div>
  );
}
