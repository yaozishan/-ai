"use client";
import Link from "next/link";
import { useEffect, useState } from "react";
import { getShareCode } from "@/lib/share";

export default function Home() {
  const [hoveredCard, setHoveredCard] = useState<number | null>(null);
  const [code, setCode] = useState("");
  useEffect(() => { setCode(getShareCode()); }, []);
  const href = (p: string) => (code ? `${p}?sharecode=${encodeURIComponent(code)}` : p);

  // 四大板块：拍照/上传错题、课程推荐、举一反三、学习报告
  const features = [
    {
      title: "拍照 / 上传错题",
      desc: "拍照后框选一道题，AI 自动识别并给出答案与解析",
      icon: "📸",
      color: "bg-blue-400",
      accent: "text-blue-600",
      link: "/upload",
    },
    {
      title: "课程推荐",
      desc: "输入知识点关键词，直接跳转 B 站搜索讲解视频",
      icon: "🎬",
      color: "bg-rose-400",
      accent: "text-rose-600",
      link: "/recommend",
    },
    {
      title: "举一反三 / 相似题推荐",
      desc: "根据当前错题，AI 生成 1-3 道同知识点变式题，「再做一题」检验是否真正掌握",
      icon: "🔁",
      color: "bg-violet-400",
      accent: "text-violet-600",
      link: "/variants",
    },
    {
      title: "学习报告",
      desc: "每周错题数量、正确率变化、薄弱知识点排行，生成可分享复习报告或导出 PDF",
      icon: "📊",
      color: "bg-indigo-400",
      accent: "text-indigo-600",
      link: "/report",
    },
  ];

  return (
    <main className="min-h-screen bg-transparent py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto space-y-12">
        <header className="text-center space-y-4">
          <div className="inline-block bg-white/80 px-6 py-2 rounded-full shadow-sm text-blue-600 font-bold tracking-wide mb-4">
            ✨ 你的专属错题管家
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold text-slate-800 drop-shadow-sm">
            错题复盘 <span className="text-rose-400">AI 助手</span>
          </h1>
          <p className="text-lg text-slate-500 max-w-2xl mx-auto">
            告别盲目刷题，让每一道错题都发挥最大价值。AI 帮你找准盲点，定制专属复习计划。
          </p>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mt-12">
          {features.map((item, index) => (
            <Link href={href(item.link)} key={index}>
              <div
                onMouseEnter={() => setHoveredCard(index)}
                onMouseLeave={() => setHoveredCard(null)}
                className={`
                  relative overflow-hidden bg-white/90 rounded-3xl p-8 cursor-pointer
                  transition-all duration-300 ease-out
                  border-b-8 ${item.color.replace('bg-', 'border-')}
                  shadow-[0_10px_24px_rgba(122,144,238,0.14)]
                  ${hoveredCard === index ? '-translate-y-2 shadow-[0_20px_34px_rgba(122,144,238,0.22)]' : 'translate-y-0'}
                `}
              >
                <div className={`absolute -right-8 -top-8 w-32 h-32 opacity-15 rounded-full ${item.color}`}></div>
                <div className="flex items-start gap-6 relative z-10">
                  <div className={`
                    flex items-center justify-center w-16 h-16 rounded-2xl text-3xl
                    bg-white shadow-sm border-2 border-blue-50
                    ${hoveredCard === index ? 'rotate-6 scale-110 transition-transform duration-300' : 'transition-transform duration-300'}
                  `}>
                    {item.icon}
                  </div>
                  <div className="flex-1">
                    <h3 className="text-xl font-bold text-slate-700 mb-2">{item.title}</h3>
                    <p className="text-slate-500 leading-relaxed text-sm">{item.desc}</p>
                  </div>
                </div>
                <div className="mt-8 flex justify-end items-center text-sm font-semibold">
                  <span className={`${item.accent} flex items-center gap-1`}>
                    点击进入 <span className="text-lg">→</span>
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </main>
  );
}
