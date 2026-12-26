"use client";

/** 读取分享链接中的访问凭据 */
export function getShareCode(): string {
  if (typeof window === "undefined") return "";
  return new URLSearchParams(window.location.search).get("sharecode") || "";
}

/** 给站内路径或 API 路径附加访问凭据，保证在线分享时可正常访问 */
export function withShare(path: string): string {
  const code = getShareCode();
  if (!code) return path;
  const [base, query = ""] = path.split("?");
  const params = new URLSearchParams(query);
  if (!params.has("sharecode")) params.set("sharecode", code);
  return `${base}?${params.toString()}`;
}
