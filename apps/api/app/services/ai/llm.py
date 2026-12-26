"""OpenAI 兼容大模型统一封装（智谱免费视觉 / DeepSeek / 其他兼容接口）。"""
import base64
import json
import re
import time

import httpx

from ...config import settings


class RateLimitError(RuntimeError):
    """模型服务限流（429）。"""


def _openai_completion(messages: list[dict], temperature: float) -> str:
    """调用 OpenAI 兼容 chat/completions 接口（支持文本与图片输入）。"""
    url = f"{settings.llm_base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.llm_model,
        "messages": messages,
        "temperature": temperature,
        "stream": False,
    }
    # 免费模型偶发 429 限流，短退避自动重试（总耗时控制在公网网关超时内）
    for attempt, wait in enumerate((2.0, 4.0, 8.0)):
        with httpx.Client(timeout=240.0) as client:
            resp = client.post(
                url,
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json=payload,
            )
        if resp.status_code == 429 and attempt < 2:
            time.sleep(wait)
            continue
        break
    if resp.status_code == 429:
        raise RateLimitError("免费模型当前请求过于频繁，请稍后十几秒再试")
    if resp.status_code >= 400:
        raise RuntimeError(f"{settings.llm_provider} API {resp.status_code}: {resp.text[:300]}")
    return resp.json()["choices"][0]["message"]["content"]


def chat(prompt: str, system: str = "你是大学课程教学与命题专家。", temperature: float | None = None) -> str:
    """调用大模型，返回纯文本。"""
    temp = temperature or settings.llm_temperature
    messages = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    return _openai_completion(messages, temp)


def chat_vision(prompt: str, image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """把图片 + 提示词一起发给视觉模型，返回识别结果文本。"""
    data_url = f"data:{mime_type};base64,{base64.b64encode(image_bytes).decode('ascii')}"
    messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": data_url}},
        ],
    }]
    return _openai_completion(messages, 0.2)


def _escape_control_chars(raw: str) -> str:
    """转义 JSON 字符串内的裸控制字符（模型偶尔输出未转义的换行/制表符）。"""
    out: list[str] = []
    in_str = False
    escape = False
    for ch in raw:
        if escape:
            out.append(ch)
            escape = False
            continue
        if ch == "\\":
            out.append(ch)
            escape = True
            continue
        if ch == '"':
            in_str = not in_str
            out.append(ch)
            continue
        if in_str and ord(ch) < 0x20:
            out.append({"\n": "\\n", "\r": "\\r", "\t": "\\t"}.get(ch, " "))
            continue
        out.append(ch)
    return "".join(out)


def _parse_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
        if raw.endswith("```"):
            raw = raw[:-3].strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    # 容错 1：模型把真实换行/制表符写进 JSON 字符串
    try:
        return json.loads(_escape_control_chars(raw))
    except json.JSONDecodeError:
        pass
    # 容错 2：模型常把 LaTeX（\lim、\frac、\to）写进 JSON 却未转义反斜杠
    fixed = re.sub(r'(?<!\\)\\([^\\"])', r'\\\\\1', raw)
    try:
        return json.loads(fixed)
    except json.JSONDecodeError:
        return json.loads(_escape_control_chars(fixed))


def chat_json(prompt: str, system: str = "你是大学课程教学与命题专家。请严格输出合法 JSON。") -> dict:
    """调用大模型并解析 JSON。"""
    return _parse_json(chat(prompt, system=system, temperature=0.3))
