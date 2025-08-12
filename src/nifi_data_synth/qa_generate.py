from __future__ import annotations

from typing import Dict, List, Tuple

from .config import GenerationConfig
from .kb import select_evidence
from .llm import LLMClient


def generate_qas_for_seed(
    seed_id: str | None,
    seed_text: str,
    topic_pairs: List[Tuple[str, str]],
    kb: List[Dict],
    cfg: GenerationConfig,
) -> List[Dict]:
    client = LLMClient(model=cfg.model, temperature=cfg.temperature)
    outputs: List[Dict] = []
    total_needed = cfg.qa_per_seed
    for topic, subtopic in topic_pairs:
        if len(outputs) >= total_needed:
            break
        evidence = select_evidence(kb, query=f"{seed_text} {topic} {subtopic}", top_k=3)
        context = "\n".join(e["chunk"] for e in evidence)
        qa = client.generate_qa(topic=topic, subtopic=subtopic, seed=seed_text, context=context)
        outputs.append({
            "seed_id": seed_id,
            "topic": topic,
            "subtopic": subtopic,
            "question": qa["question"],
            "answer": qa["answer"],
            "evidence": evidence,
        })
    return outputs