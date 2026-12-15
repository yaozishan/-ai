"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const TABS = [
  { href: "/", label: "错题复盘", icon: "🔍" },
  { href: "/mistakes", label: "历史错题", icon: "📋" },
];

export default function Nav() {
  const path = usePathname();
  return (
    <nav className="bg-white/80 border-b border-slate-200 sticky top-0 z-20 backdrop-blur-md">
      <div className="max-w-5xl mx-auto px-6 h-16 flex items-center gap-8">
        <Link href="/" className="flex items-center gap-2 font-bold text-lg shrink-0">
          <span className="w-9 h-9 rounded-xl hero-gradient flex items-center justify-center text-white shadow-md">🔍</span>
          <span>错题复盘 <span className="hero-text">AI</span></span>
        </Link>
        <div className="flex gap-1">
          {TABS.map((t) => {
            const active = path === t.href;
            return (
              <Link
                key={t.href}
                href={t.href}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition ${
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
