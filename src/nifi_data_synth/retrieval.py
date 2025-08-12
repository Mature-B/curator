from __future__ import annotations

from typing import Any, Dict, List, Tuple
import json
import os

from .config import RetrievalConfig


def _try_import_elasticsearch():
    try:
        from elasticsearch import Elasticsearch  # type: ignore
        return Elasticsearch
    except Exception:  # pragma: no cover - optional dep
        return None


def search_elasticsearch(queries: List[str], cfg: RetrievalConfig) -> List[Dict[str, Any]]:
    Elasticsearch = _try_import_elasticsearch()
    if not Elasticsearch or not cfg.elasticsearch_url or not cfg.elasticsearch_index:
        return []
    client = Elasticsearch(cfg.elasticsearch_url)
    combined_query = {
        "bool": {
            "should": [
                {"multi_match": {"query": q, "fields": ["title^3", "content^1", "tags^2"], "type": "best_fields"}}
                for q in queries
            ]
        }
    }
    res = client.search(index=cfg.elasticsearch_index, query=combined_query, size=cfg.top_k)
    docs: List[Dict[str, Any]] = []
    for hit in res["hits"]["hits"]:
        score = float(hit.get("_score", 0.0))
        if score < cfg.min_score:
            continue
        source = hit.get("_source", {})
        docs.append({
            "id": hit.get("_id"),
            "score": score,
            "title": source.get("title"),
            "content": source.get("content"),
            "raw": source,
        })
    return docs[: cfg.rerank_k]


def fallback_retrieval(queries: List[str], corpus: List[Dict[str, Any]], top_k: int = 8) -> List[Dict[str, Any]]:
    def score(doc: Dict[str, Any]) -> float:
        text = f"{doc.get('title','')}\n{doc.get('content','')}".lower()
        return sum(text.count(q.lower()) for q in queries)

    ranked = sorted(corpus, key=score, reverse=True)
    return [d for d in ranked if score(d) > 0][:top_k]


def build_local_corpus_from_env() -> List[Dict[str, Any]]:
    path = os.environ.get("SYNTH_LOCAL_CORPUS_JSONL")
    if not path or not os.path.exists(path):
        return []
    docs: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                docs.append(json.loads(line))
            except Exception:
                continue
    return docs