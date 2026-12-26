"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { getShareCode } from "@/lib/share";
import MathText from "@/components/math-text";

type Health = { ai_enabled: boolean; vision_enabled: boolean; model: string };
type Recognized = { stem: string; answer: string };
type UploadResult = {
  upload_id: number;
  question_id: number;
  image_url: string | null;
  recognized: Recognized | null;
  answer: string;
  correct_solution: string | null;
  ai_enabled: boolean;
  message: string;
};
type TaskStart = { task_id: string; status: string; message: string };
type TaskStatus = { task_id: string; status: "pending" | "done" | "error"; result?: UploadResult; error?: string };
type Rect = { x: number; y: number; w: number; h: number };

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [dragOver, setDragOver] = useState(false);
  const [cropRect, setCropRect] = useState<Rect | null>(null);
  const [dragStart, setDragStart] = useState<{ x: number; y: number } | null>(null);
  const [croppedFile, setCroppedFile] = useState<File | null>(null);
  const [croppedUrl, setCroppedUrl] = useState("");
  const [health, setHealth] = useState<Health | null>(null);
  const [loading, setLoading] = useState(false);
  const [taskId, setTaskId] = useState("");
  const [waited, setWaited] = useState(0);
  const [error, setError] = useState("");
  const [result, setResult] = useState<UploadResult | null>(null);
  const [code, setCode] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);
  const imgRef = useRef<HTMLImageElement>(null);

  useEffect(() => {
    setCode(getShareCode());
    api.get<Health>("/health").then(setHealth).catch(() => {});
  }, []);

  // 后台识别期间轮询结果，绕开公网网关 30 秒长请求超时
  useEffect(() => {
    if (!taskId) return;
    let cancelled = false;
    const ticker = setInterval(() => setWaited((s) => s + 1), 1000);
    (async () => {
      for (let i = 0; i < 120; i++) {
        try {
          const t = await api.get<TaskStatus>(`/uploads/tasks/${taskId}`);
          if (cancelled) return;
          if (t.status === "done" && t.result) {
            setResult(t.result);
            setTaskId("");
            setLoading(false);
            return;
          }
          if (t.status === "error") {
            setError(t.error || "识别失败，请稍后重试");
            setTaskId("");
            setLoading(false);
            return;
          }
        } catch (e) {
          if (cancelled) return;
          setError(`查询进度失败：${e}`);
          setTaskId("");
          setLoading(false);
          return;
        }
        await new Promise((r) => setTimeout(r, 3000));
      }
      if (!cancelled) {
        setError("识别耗时较长，请稍后重试");
        setTaskId("");
        setLoading(false);
      }
    })();
    return () => { cancelled = true; clearInterval(ticker); };
  }, [taskId]);

  const href = (p: string) => (code ? `${p}?sharecode=${encodeURIComponent(code)}` : p);

  function resetSelection() {
    setFile(null);
    setPreview("");
    setCropRect(null);
    setDragStart(null);
    setCroppedFile(null);
    setCroppedUrl("");
    setError("");
    setResult(null);
  }

  function pickFile(f: File | null) {
    if (!f) return;
    resetSelection();
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  function localPoint(e: React.PointerEvent<HTMLDivElement>) {
    const box = e.currentTarget.getBoundingClientRect();
    return { x: e.clientX - box.left, y: e.clientY - box.top };
  }

  function onPointerDown(e: React.PointerEvent<HTMLDivElement>) {
    if (loading) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    const p = localPoint(e);
    setDragStart(p);
    setCropRect({ x: p.x, y: p.y, w: 0, h: 0 });
  }

  function onPointerMove(e: React.PointerEvent<HTMLDivElement>) {
    if (!dragStart) return;
    const p = localPoint(e);
    setCropRect({
      x: Math.min(dragStart.x, p.x),
      y: Math.min(dragStart.y, p.y),
      w: Math.abs(p.x - dragStart.x),
      h: Math.abs(p.y - dragStart.y),
    });
  }

  function onPointerUp() {
    setDragStart(null);
    setCropRect((prev) => (prev && prev.w >= 20 && prev.h >= 20 ? prev : null));
  }

  function applyCrop() {
    const img = imgRef.current;
    if (!img || !cropRect || cropRect.w < 20 || cropRect.h < 20) return;
    const scaleX = img.naturalWidth / img.clientWidth;
    const scaleY = img.naturalHeight / img.clientHeight;
    const sx = Math.max(0, Math.round(cropRect.x * scaleX));
    const sy = Math.max(0, Math.round(cropRect.y * scaleY));
    const sw = Math.min(img.naturalWidth - sx, Math.round(cropRect.w * scaleX));
    const sh = Math.min(img.naturalHeight - sy, Math.round(cropRect.h * scaleY));
    if (sw < 20 || sh < 20) return;
    const canvas = document.createElement("canvas");
    canvas.width = sw;
    canvas.height = sh;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.drawImage(img, sx, sy, sw, sh, 0, 0, sw, sh);
    canvas.toBlob((blob) => {
      if (!blob) return;
      setCroppedFile(new File([blob], "crop.jpg", { type: "image/jpeg" }));
      setCroppedUrl(URL.createObjectURL(blob));
      setCropRect(null);
      setError("");
    }, "image/jpeg", 0.92);
  }

  async function submit() {
    setError("");
    setResult(null);
    const target = croppedFile || file;
    if (!target) {
      setError("请先选择或拍摄错题图片");
      return;
    }
    setLoading(true);
    setWaited(0);
    try {
      const fd = new FormData();
      fd.append("image", target);
      const started = await api.upload<TaskStart>("/uploads/mistakes", fd);
      setTaskId(started.task_id);
    } catch (e) {
      setError(`提交失败：${e}`);
      setLoading(false);
    }
  }

  const ready = health?.vision_enabled !== false;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold">📸 拍照 / 上传错题</h1>
        <p className="text-slate-500 text-sm mt-1">
          拍照后在图上框选要做的那一道题，AI 给出答案与解析，一键进入举一反三
        </p>
        <div className="mt-2 inline-flex items-center gap-2 text-xs">
          <span className={`px-2.5 py-1 rounded-full font-medium ${
            health?.vision_enabled ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"
          }`}>
            {health?.vision_enabled
              ? `✅ AI 图片识别已就绪（${health.model}，免费）`
              : "⚠️ 未配置 API Key，暂无法识别图片"}
          </span>
        </div>
      </header>

      <div className="card p-6 space-y-5 max-w-2xl">
        {!file ? (
          <div
            onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={() => setDragOver(false)}
            onDrop={(e) => { e.preventDefault(); setDragOver(false); pickFile(e.dataTransfer.files[0]); }}
            onClick={() => inputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl min-h-64 flex flex-col items-center justify-center cursor-pointer transition ${
              dragOver ? "border-indigo-500 bg-indigo-50" : "border-slate-300 hover:border-indigo-400 bg-slate-50"
            }`}
          >
            <div className="text-center text-slate-400 p-6">
              <p className="text-4xl mb-3">📷</p>
              <p className="font-medium text-slate-600">点击拍照 / 选择图片，或拖拽到此处</p>
              <p className="text-xs mt-2">支持 JPG / PNG / WEBP / GIF，单张不超过 10MB</p>
            </div>
          </div>
        ) : croppedFile && croppedUrl ? (
          <div className="space-y-3">
            <div className="rounded-2xl bg-slate-50 border border-slate-200 p-4 flex flex-col items-center">
              <p className="text-xs text-emerald-700 font-medium mb-2">✂️ 已裁剪，提交时只识别这一道题</p>
              <img src={croppedUrl} alt="裁剪后的题目" className="max-h-72 max-w-full rounded-xl object-contain shadow" />
            </div>
            <div className="flex flex-wrap gap-3 text-xs">
              <button type="button" onClick={() => { setCroppedFile(null); setCroppedUrl(""); setCropRect(null); }}
                disabled={loading} className="px-3 py-1.5 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 disabled:opacity-50">
                ✂️ 重新框选
              </button>
              <button type="button" onClick={resetSelection} disabled={loading}
                className="px-3 py-1.5 rounded-lg bg-slate-100 text-slate-600 hover:bg-slate-200 disabled:opacity-50">
                换一张图片
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            <p className="text-xs text-indigo-700 bg-indigo-50 rounded-lg px-3 py-2">
              ✂️ 在图片上按住拖动，框选要识别的那一道题，再点「应用裁剪」
            </p>
            <div className="rounded-2xl bg-slate-50 border border-slate-200 p-4 flex justify-center">
              <div className="relative inline-block select-none" style={{ touchAction: "none" }}>
                <img ref={imgRef} src={preview} alt="错题预览"
                  className="block max-h-80 max-w-full rounded-xl object-contain shadow"
                  draggable={false} />
                <div
                  className="absolute inset-0 cursor-crosshair"
                  onPointerDown={onPointerDown}
                  onPointerMove={onPointerMove}
                  onPointerUp={onPointerUp}
                  onPointerCancel={onPointerUp}
                  style={{ touchAction: "none" }}
                >
                  {cropRect && (
                    <div
                      className="absolute border-2 border-dashed border-indigo-500 pointer-events-none"
                      style={{
                        left: cropRect.x, top: cropRect.y, width: cropRect.w, height: cropRect.h,
                        boxShadow: "0 0 0 9999px rgba(15,23,42,0.45)",
                      }}
                    />
                  )}
                </div>
              </div>
            </div>
            <div className="flex flex-wrap items-center gap-3 text-xs">
              <button type="button" onClick={applyCrop}
                disabled={!cropRect || cropRect.w < 20 || cropRect.h < 20 || loading}
                className="px-3 py-1.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-40">
                ✅ 应用裁剪
              </button>
              {cropRect && (
                <button type="button" onClick={() => setCropRect(null)} disabled={loading}
                  className="px-3 py-1.5 rounded-lg bg-slate-100 text-slate-600 hover:bg-slate-200">
                  清除框选
                </button>
              )}
              <button type="button" onClick={resetSelection} disabled={loading}
                className="px-3 py-1.5 rounded-lg bg-rose-50 text-rose-600 hover:bg-rose-100">
                移除重选
              </button>
            </div>
          </div>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          capture="environment"
          className="hidden"
          onChange={(e) => pickFile(e.target.files?.[0] || null)}
        />

        {error && <p className="text-sm text-rose-600 bg-rose-50 rounded-lg px-3 py-2">{error}</p>}
        {!ready && (
          <p className="text-sm text-amber-700 bg-amber-50 rounded-lg px-3 py-2">
            请先在 <code className="font-mono">apps/api/.env</code> 中填写 <code className="font-mono">LLM_API_KEY</code> 并重启后端，即可一键识别录入。
          </p>
        )}
        {loading && taskId && (
          <div className="text-sm text-indigo-700 bg-indigo-50 rounded-lg px-3 py-3 flex items-center gap-2">
            <span className="animate-spin">⏳</span>
            <span>图片已上传，AI 正在识别并解答…（已等待 {waited} 秒，免费模型偶尔排队，请稍候）</span>
          </div>
        )}

        <button onClick={submit} disabled={loading || !ready || !file}
          className="w-full py-3 bg-gradient-to-r from-indigo-500 to-violet-500 text-white rounded-lg text-sm font-medium hover:opacity-90 disabled:opacity-50 shadow">
          {loading ? "⏳ AI 识别并解答中…" : "✅ 提交并获取答案解析"}
        </button>
      </div>

      {result && (
        <div className="card p-6 space-y-4 border-indigo-200 max-w-2xl">
          <div className="flex items-center gap-2">
            <span className="text-xl">🎉</span>
            <h2 className="font-bold text-lg">录入成功</h2>
            <span className="text-xs px-2 py-0.5 rounded bg-indigo-50 text-indigo-600">错题 #{result.question_id}</span>
          </div>
          <p className="text-sm text-slate-500">{result.message}</p>
          {result.recognized?.stem && (
            <div className="bg-indigo-50 rounded-lg p-3 text-sm">
              <p className="font-medium text-indigo-800">🔍 AI 识别结果</p>
              <MathText text={result.recognized.stem} className="mt-1 text-slate-700" />
            </div>
          )}
          {result.image_url && <img src={result.image_url} alt="已上传错题" className="max-h-48 rounded-lg border border-slate-200" />}
          {result.answer && (
            <div className="bg-emerald-50 rounded-lg p-3 text-sm">
              <p className="font-medium text-emerald-800">✅ 正确答案</p>
              <MathText text={result.answer} className="mt-1 text-slate-700" />
            </div>
          )}
          {result.correct_solution && (
            <div className="bg-sky-50 rounded-lg p-3 text-sm">
              <p className="font-medium text-sky-800">📖 答案解析</p>
              <MathText text={result.correct_solution} className="mt-1 text-slate-700" />
            </div>
          )}
          <div className="flex flex-wrap gap-3 pt-1">
            <Link href={href(`/variants?question_id=${result.question_id}`)}
              className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium hover:bg-indigo-700">
              🔁 去举一反三
            </Link>
            <Link href={href("/report")}
              className="px-4 py-2 bg-slate-100 text-slate-700 rounded-lg text-sm font-medium hover:bg-slate-200">
              📊 查看学习报告
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
