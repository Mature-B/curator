from __future__ import annotations

import re
from typing import Dict, List


_SENT_SPLIT = re.compile(r"(?<=[。！？.!?])\s+")


def chunk_text(text: str, max_sentences: int = 6) -> List[str]:
    sentences = _SENT_SPLIT.split(text.strip())
    chunks: List[str] = []
    for i in range(0, len(sentences), max_sentences):
        piece = " ".join(sentences[i : i + max_sentences]).strip()
        if piece:
            chunks.append(piece)
    return chunks


def build_kb(docs: List[Dict], max_sentences: int = 6) -> List[Dict]:
    kb: List[Dict] = []
    for d in docs:
        content = (d.get("content") or "").strip()
        if not content:
            continue
        for chunk in chunk_text(content, max_sentences=max_sentences):
            kb.append({
                "doc_id": d.get("id"),
                "title": d.get("title"),
                "chunk": chunk,
                "source": d,
            })
    return kb


def select_evidence(kb: List[Dict], query: str, top_k: int = 3) -> List[Dict]:
    query_l = query.lower()
    def score(e: Dict) -> int:
        return sum(query_l.count(tok) for tok in query_l.split() if tok)
    ranked = sorted(kb, key=score, reverse=True)
    return ranked[:top_k]