from __future__ import annotations

import os
from typing import Dict, List, Optional

try:  # optional dependency
    from openai import OpenAI  # type: ignore
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore


class LLMClient:
    def __init__(self, model: Optional[str] = None, temperature: float = 0.3) -> None:
        self.model = model
        self.temperature = temperature
        self._client = None
        if model and OpenAI is not None:
            self._client = OpenAI()

    def generate_qa(self, topic: str, subtopic: Optional[str], seed: str, context: str) -> Dict[str, str]:
        if self._client and self.model:
            prompt = (
                f"你是一个知识严谨的数据合成助手。基于下列主题和证据，生成一个高质量的问答。\n"
                f"主题: {topic} | 子主题: {subtopic or ''}\n"
                f"种子: {seed}\n"
                f"证据: {context}\n"
                f"请输出JSON，包含 question 和 answer 字段。"
            )
            resp = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                response_format={"type": "json_object"},
            )
            content = resp.choices[0].message.content or "{}"
            try:
                import json
                data = json.loads(content)
                q = data.get("question") or f"关于{topic}的常见问题是什么？"
                a = data.get("answer") or context[:256]
                return {"question": q, "answer": a}
            except Exception:
                pass
        # Fallback mock generation
        question = f"关于{topic}{(' - ' + subtopic) if subtopic else ''}，{seed} 有哪些要点？"
        answer = f"依据证据可知：{context[:380]}"
        return {"question": question, "answer": answer}