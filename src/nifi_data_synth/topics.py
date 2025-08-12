from __future__ import annotations

from typing import List, Tuple

from .config import TopicConfig


def generate_topics_and_subtopics(seed_text: str, cfg: TopicConfig) -> List[Tuple[str, str]]:
    tokens = [t for t in seed_text.replace("\n", " ").split(" ") if t]
    base = tokens[: cfg.max_topics] or [seed_text[:10] or "主题"]
    pairs: List[Tuple[str, str]] = []
    for i, t in enumerate(base):
        for j in range(cfg.max_subtopics_per_topic):
            pairs.append((t, f"子主题{j+1}"))
    return pairs