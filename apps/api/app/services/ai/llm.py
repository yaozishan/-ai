"""LiteLLM 统一封装。"""
import json

from ...config import settings


def chat(prompt: str, system: str = "你是大学课程教学与命题专家。", temperature: float | None = None) -> str:
    """调用大模型，返回纯文本。"""
    import litellm

    resp = litellm.completion(
        model=settings.litellm_model,
        api_key=settings.llm_api_key,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        temperature=temperature or settings.llm_temperature,
    )
    return resp.choices[0].message.content


def chat_json(prompt: str, system: str = "你是大学课程教学与命题专家。请严格输出合法 JSON。") -> dict:
    """调用大模型并解析 JSON。"""
    raw = chat(prompt, system=system, temperature=0.3)
    # 容错：去掉 ```json 包裹
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
        if raw.endswith("```"):
            raw = raw[:-3].strip()
    return json.loads(raw)
