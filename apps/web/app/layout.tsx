import "./globals.css";
import "katex/dist/katex.min.css";
import Nav from "@/components/nav";

export const metadata = { title: "错题复盘 AI 助手" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh">
      <body>
        <Nav />
        <main className="max-w-6xl mx-auto px-6 py-8">{children}</main>
      </body>
    </html>
  );
}
