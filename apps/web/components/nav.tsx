"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { getShareCode } from "@/lib/share";

const TABS = [
  { href: "/", label: "首页", icon: "🏠" },
  { href: "/upload", label: "拍照录题", icon: "📸" },
  { href: "/recommend", label: "课程推荐", icon: "🎬" },
  { href: "/variants", label: "举一反三", icon: "🔁" },
  { href: "/report", label: "学习报告", icon: "📊" },
];

export default function Nav() {
  const path = usePathname();
  const [code, setCode] = useState("");
  useEffect(() => { setCode(getShareCode()); }, []);
  const href = (p: string) => (code ? `${p}?sharecode=${encodeURIComponent(code)}` : p);

  return (
    <nav className="bg-white/80 border-b border-slate-200 sticky top-0 z-20 backdrop-blur-md">
      <div className="max-w-6xl mx-auto px-6 min-h-16 flex items-center gap-6 flex-wrap py-2">
        <Link href={href("/")} className="flex items-center gap-2 font-bold text-lg shrink-0">
          <span className="w-9 h-9 rounded-xl hero-gradient flex items-center justify-center text-white shadow-md">🔍</span>
          <span>错题复盘 <span className="hero-text">AI</span></span>
        </Link>
        <div className="flex gap-1 overflow-x-auto">
          {TABS.map((t) => {
            const active = path === t.href;
            return (
              <Link
                key={t.href}
                href={href(t.href)}
                className={`px-3.5 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition ${
                  active
                    ? "bg-indigo-50 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                <span className="mr-1.5">{t.icon}</span>
                {t.label}
              </Link>
            );
          })}
        </div>
      </div>
    </nav>
  );
}
