"use client";
import { useRef, useState } from "react";

type Rect = { x: number; y: number; w: number; h: number };

export default function ImageCropper({
  onSubmit,
  onCancel,
  submitting = false,
}: {
  onSubmit: (file: File) => void;
  onCancel: () => void;
  submitting?: boolean;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [cropRect, setCropRect] = useState<Rect | null>(null);
  const [dragStart, setDragStart] = useState<{ x: number; y: number } | null>(null);
  const [croppedFile, setCroppedFile] = useState<File | null>(null);
  const [croppedUrl, setCroppedUrl] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);
  const imgRef = useRef<HTMLImageElement>(null);

  function pickFile(f: File | null) {
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setCropRect(null);
    setDragStart(null);
    setCroppedFile(null);
    setCroppedUrl("");
  }

  function localPoint(e: React.PointerEvent<HTMLDivElement>) {
    const box = e.currentTarget.getBoundingClientRect();
    return { x: e.clientX - box.left, y: e.clientY - box.top };
  }

  function onPointerDown(e: React.PointerEvent<HTMLDivElement>) {
    if (submitting) return;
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
      setCroppedFile(new File([blob], "answer.jpg", { type: "image/jpeg" }));
      setCroppedUrl(URL.createObjectURL(blob));
      setCropRect(null);
    }, "image/jpeg", 0.92);
  }

  return (
    <div className="rounded-xl border border-indigo-200 bg-indigo-50/40 p-4 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-xs font-medium text-indigo-800">📷 拍照作答（手写答案）</p>
        <button type="button" onClick={onCancel} disabled={submitting}
          className="text-xs text-slate-500 hover:text-rose-600 disabled:opacity-50">收起</button>
      </div>

      {!file ? (
        <div onClick={() => inputRef.current?.click()}
          className="border-2 border-dashed border-indigo-300 rounded-xl min-h-40 flex flex-col items-center justify-center cursor-pointer bg-white/60 hover:border-indigo-500">
          <p className="text-3xl mb-2">✍️</p>
          <p className="text-xs text-slate-600 font-medium">点击拍照 / 选择手写作答图片</p>
          <p className="text-[11px] text-slate-400 mt-1">支持 JPG / PNG / WEBP，不超过 10MB</p>
        </div>
      ) : croppedFile && croppedUrl ? (
        <div className="space-y-3">
          <div className="bg-white rounded-xl border border-slate-200 p-3 flex flex-col items-center">
            <p className="text-[11px] text-emerald-700 font-medium mb-2">✂️ 已裁剪，将只识别这部分手写答案</p>
            <img src={croppedUrl} alt="裁剪后的手写答案" className="max-h-56 max-w-full rounded-lg object-contain" />
          </div>
          <div className="flex flex-wrap gap-2 text-xs">
            <button type="button" onClick={() => croppedFile && onSubmit(croppedFile)} disabled={submitting}
              className="px-3 py-1.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-50">
              {submitting ? "⏳ 识别判分中…" : "✅ 提交拍照判分"}
            </button>
            <button type="button" onClick={() => { setCroppedFile(null); setCroppedUrl(""); }}
              disabled={submitting} className="px-3 py-1.5 rounded-lg bg-white text-indigo-700 border border-indigo-200 hover:bg-indigo-100 disabled:opacity-50">
              ✂️ 重新框选
            </button>
            <button type="button" onClick={() => pickFile(null)} disabled={submitting}
              className="px-3 py-1.5 rounded-lg bg-white text-slate-600 border border-slate-200 hover:bg-slate-50 disabled:opacity-50">
              换一张
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          <p className="text-[11px] text-indigo-700">在图片上按住拖动，框选你写的答案区域，再点「应用裁剪」</p>
          <div className="bg-white rounded-xl border border-slate-200 p-3 flex justify-center">
            <div className="relative inline-block select-none" style={{ touchAction: "none" }}>
              <img ref={imgRef} src={preview} alt="手写答案预览"
                className="block max-h-64 max-w-full rounded-lg object-contain" draggable={false} />
              <div className="absolute inset-0 cursor-crosshair" style={{ touchAction: "none" }}
                onPointerDown={onPointerDown} onPointerMove={onPointerMove}
                onPointerUp={onPointerUp} onPointerCancel={onPointerUp}>
                {cropRect && (
                  <div className="absolute border-2 border-dashed border-indigo-500 pointer-events-none"
                    style={{
                      left: cropRect.x, top: cropRect.y, width: cropRect.w, height: cropRect.h,
                      boxShadow: "0 0 0 9999px rgba(15,23,42,0.45)",
                    }} />
                )}
              </div>
            </div>
          </div>
          <div className="flex flex-wrap gap-2 text-xs">
            <button type="button" onClick={applyCrop}
              disabled={!cropRect || cropRect.w < 20 || cropRect.h < 20 || submitting}
              className="px-3 py-1.5 rounded-lg bg-indigo-600 text-white font-medium hover:bg-indigo-700 disabled:opacity-40">
              ✅ 应用裁剪
            </button>
            {cropRect && (
              <button type="button" onClick={() => setCropRect(null)} disabled={submitting}
                className="px-3 py-1.5 rounded-lg bg-white text-slate-600 border border-slate-200 hover:bg-slate-50">
                清除框选
              </button>
            )}
            <button type="button" onClick={() => pickFile(null)} disabled={submitting}
              className="px-3 py-1.5 rounded-lg bg-rose-50 text-rose-600 hover:bg-rose-100 disabled:opacity-50">
              移除
            </button>
          </div>
        </div>
      )}
      <input ref={inputRef} type="file" accept="image/*" capture="environment" className="hidden"
        onChange={(e) => pickFile(e.target.files?.[0] || null)} />
    </div>
  );
}
