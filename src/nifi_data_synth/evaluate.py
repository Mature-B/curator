from __future__ import annotations

from typing import Dict


def bleu_lite(reference: str, candidate: str) -> float:
    ref_tokens = reference.split()
    cand_tokens = candidate.split()
    if not ref_tokens or not cand_tokens:
        return 0.0
    ref_set = set(ref_tokens)
    overlap = sum(1 for t in cand_tokens if t in ref_set)
    return overlap / max(len(cand_tokens), 1)


def jaccard_similarity(a: str, b: str) -> float:
    sa = set(a.split())
    sb = set(b.split())
    if not sa and not sb:
        return 0.0
    inter = len(sa & sb)
    union = len(sa | sb) or 1
    return inter / union


def judge_and_score(answer: str, context: str) -> Dict[str, float]:
    return {
        "bleu_lite": bleu_lite(context, answer),
        "semantic_sim": jaccard_similarity(context, answer),
    }


def passes_threshold(metrics: Dict[str, float], min_bleu: float, min_semantic: float) -> bool:
    return metrics.get("bleu_lite", 0.0) >= min_bleu and metrics.get("semantic_sim", 0.0) >= min_semantic