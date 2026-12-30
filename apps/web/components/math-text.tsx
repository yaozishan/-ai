"use client";

import katex from "katex";
import { Fragment } from "react";

type Token = { kind: "text" | "math"; value: string; display?: boolean };

const CJK = /[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\n]/;
const COMMAND = /\\[a-zA-Z]+/g;

/** 在公式大括号内部允许出现中文（如 \text{设}），其余位置遇到中文/中文标点即断开 */
function scanMathChar(text: string, from: number, dir: 1 | -1): number {
  let i = from;
  let depth = 0;
  while (i >= 0 && i < text.length) {
    const ch = text[i];
    if (dir === 1) {
      if (ch === "{") depth++;
      else if (ch === "}") {
        if (depth === 0) break;
        depth--;
      }
    } else {
      if (ch === "}") depth++;
      else if (ch === "{") {
        if (depth === 0) break;
        depth--;
      }
    }
    if (depth === 0 && CJK.test(ch)) break;
    i += dir;
  }
  return dir === 1 ? i : i + 1;
}

function renderMath(expr: string, display: boolean): string {
  // 模型偶尔输出 \\frac 这类双反斜杠命令，规范为单反斜杠；合法的 \\ 换行保持不变
  const normalized = expr.replace(/\\\\(?=[a-zA-Z])/g, "\\");
  try {
    const html = katex.renderToString(normalized, {
      displayMode: display,
      throwOnError: false,
      strict: false,
      trust: false,
    });
    return html.includes("katex-error") ? "" : html;
  } catch {
    return "";
  }
}

/** 把没有 $ 包裹的裸 LaTeX 片段（含 \frac \int \ln 等命令）切成公式 token */
function splitBare(text: string): Token[] {
  const cmds: number[] = [];
  COMMAND.lastIndex = 0;
  let m: RegExpExecArray | null;
  while ((m = COMMAND.exec(text))) cmds.push(m.index);
  if (!cmds.length) return [{ kind: "text", value: text }];

  const ranges: Array<[number, number]> = [];
  for (const idx of cmds) {
    const a = scanMathChar(text, idx, -1);
    const b = scanMathChar(text, idx, 1);
    const raw = text.slice(a, b);
    const expr = raw.replace(/^[\s;,.]+|[\s;,.]+$/g, "");
    if (!expr) continue;
    const lead = raw.length - raw.replace(/^[\s;,.]+/, "").length;
    ranges.push([a + lead, a + lead + expr.length]);
  }
  ranges.sort((x, y) => x[0] - y[0]);

  const merged: Array<[number, number]> = [];
  for (const r of ranges) {
    const last = merged[merged.length - 1];
    if (last && r[0] <= last[1]) last[1] = Math.max(last[1], r[1]);
    else merged.push([r[0], r[1]]);
  }

  const tokens: Token[] = [];
  let pos = 0;
  for (const [a, b] of merged) {
    if (a > pos) tokens.push({ kind: "text", value: text.slice(pos, a) });
    tokens.push({ kind: "math", value: text.slice(a, b) });
    pos = b;
  }
  if (pos < text.length) tokens.push({ kind: "text", value: text.slice(pos) });
  return tokens;
}

/** 题库里常见的 x^2、(1+x)^3 等纯文本幂次：仅对不含 LaTeX 命令的行做轻量转换 */
function normalizePlainPowers(line: string): string {
  if (/\\/.test(line)) return line;
  return line.replace(/(\([^()$]+\)|[A-Za-z0-9])\^\{?(-?\d+)\}?/g, (_, base: string, exp: string) => `$${base}^{${exp}}$`);
}

function splitLine(line: string): Token[] {
  const tokens: Token[] = [];
  const src = normalizePlainPowers(line);
  // 兼容 $...$、$$...$$、\(...\)、\[...\] 四种模型常见公式定界符
  const delimited = /(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$|\\\[[\s\S]+?\\\]|\\\([\s\S]+?\\\))/g;
  let last = 0;
  let m: RegExpExecArray | null;
  while ((m = delimited.exec(src))) {
    if (m.index > last) tokens.push(...splitBare(src.slice(last, m.index)));
    const raw = m[0];
    const display = raw.startsWith("$$") || raw.startsWith("\\[");
    const wrap = raw.startsWith("$$") || raw.startsWith("\\[") || raw.startsWith("\\(") ? 2 : 1;
    tokens.push({ kind: "math", value: raw.slice(wrap, -wrap), display });
    last = m.index + raw.length;
  }
  if (last < src.length) tokens.push(...splitBare(src.slice(last)));
  return tokens;
}

/** 把 AI 返回的 LaTeX 源码渲染成正常数学排版，中文说明保持原样 */
export default function MathText({ text, className = "" }: { text: string; className?: string }) {
  if (!text) return null;
  const inline = /\binline\b/.test(className);
  const Root = inline ? "span" : "div";
  return (
    <Root className={`whitespace-pre-wrap ${className}`}>
      {text.split("\n").map((line, li) => (
        <Fragment key={li}>
          {li > 0 && <br />}
          {splitLine(line).map((tok, ti) => {
            if (tok.kind !== "math") return <Fragment key={ti}>{tok.value}</Fragment>;
            const html = renderMath(tok.value, !!tok.display);
            if (!html) return <Fragment key={ti}>{tok.value}</Fragment>;
            return tok.display ? (
              <span key={ti} className="block" dangerouslySetInnerHTML={{ __html: html }} />
            ) : (
              <span key={ti} dangerouslySetInnerHTML={{ __html: html }} />
            );
          })}
        </Fragment>
      ))}
    </Root>
  );
}
