"use client";
import Link from "next/link";
import { useState } from "react";

export default function Home() {
  const [hoveredCard, setHoveredCard] = useState<number | null>(null);

  // 四个错题复盘专属板块
  const features = [
    {
      title: "错题录入",
      desc: "拍照上传或手动输入，AI 自动识别题目并归类",
      icon: "📸",
      color: "bg-blue-500",
      link: "/upload",
    },
    {
      title: "智能解析",
      desc: "不仅给答案，更带你剖析错因，掌握核心考点",
      icon: "🧠",
      color: "bg-yellow-400",
      link: "/analysis",
    },
    {
      title: "错题重练",
      desc: "根据遗忘曲线，为你生成专属的错题组卷练习",
      icon: "📝",
      color: "bg-blue-400",
      link: "/practice",
    },
    {
      title: "数据看板",
      desc: "统计薄弱知识点，生成你的个性化复习手册",
      icon: "📊",
      color: "bg-yellow-500",
      link: "/dashboard",
    },
  ];

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-yellow-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-5xl mx-auto space-y-12">
        
        {/* 顶部标题区 */}
        <header className="text-center space-y-4">
          <div className="inline-block bg-white px-6 py-2 rounded-full shadow-md text-blue-600 font-bold tracking-wide mb-4">
            ✨ 你的专属错题管家
          </div>
          <h1 className="text-4xl md:text-5xl font-extrabold text-blue-900 drop-shadow-sm">
            错题复盘 <span className="text-yellow-500">AI 助手</span>
          </h1>
          <p className="text-lg text-slate-600 max-w-2xl mx-auto">
            告别盲目刷题，让每一道错题都发挥最大价值。AI 帮你找准盲点，定制专属复习计划。
          </p>
        </header>

        {/* 立体板块网格 */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mt-12">
          {features.map((item, index) => (
            <Link href={item.link} key={index}>
              <div
                onMouseEnter={() => setHoveredCard(index)}
                onMouseLeave={() => setHoveredCard(null)}
                className={`
                  relative overflow-hidden bg-white rounded-3xl p-8 cursor-pointer
                  transition-all duration-300 ease-out
                  border-b-8 ${item.color.replace('bg-', 'border-')} 
                  shadow-[0_10px_20px_rgba(0,0,0,0.08)]
                  ${hoveredCard === index ? '-translate-y-2 shadow-[0_20px_30px_rgba(0,0,0,0.12)]' : 'translate-y-0'}
                `}
              >
                {/* 装饰性背景圆 */}
                <div className={`absolute -right-8 -top-8 w-32 h-32 opacity-10 rounded-full ${item.color}`}></div>
                
                <div className="flex items-start gap-6 relative z-10">
                  {/* 立体图标 */}
                  <div className={`
                    flex items-center justify-center w-16 h-16 rounded-2xl text-3xl
                    bg-white shadow-sm border-2 border-slate-100
                    ${hoveredCard === index ? 'rotate-6 scale-110 transition-transform duration-300' : 'transition-transform duration-300'}
                  `}>
                    {item.icon}
                  </div>
                  
                  {/* 文字内容 */}
                  <div className="flex-1">
                    <h3 className="text-xl font-bold text-slate-800 mb-2">
                      {item.title}
                    </h3>
                    <p className="text-slate-500 leading-relaxed text-sm">
                      {item.desc}
                    </p>
                  </div>
                </div>
                
                {/* 底部操作提示 */}
                <div className="mt-8 flex justify-end items-center text-sm font-semibold">
                  <span className={`${item.color.replace('bg-', 'text-')} flex items-center gap-1`}>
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