from __future__ import annotations

import random
from typing import Any, Dict, List

from .config import PipelineConfig, QAItem, pipeline_input_from_dict
from .synonyms import expand_with_synonyms
from .retrieval import search_elasticsearch, fallback_retrieval, build_local_corpus_from_env
from .kb import build_kb
from .topics import generate_topics_and_subtopics
from .qa_generate import generate_qas_for_seed
from .evaluate import judge_and_score, passes_threshold


def run_pipeline(payload: Dict[str, Any]) -> Dict[str, Any]:
    pipe_in = pipeline_input_from_dict(payload)
    cfg: PipelineConfig = pipe_in.config

    random.seed(cfg.random_seed)

    # 1) Expand queries
    queries_per_seed: List[List[str]] = []
    for seed in pipe_in.seeds:
        if seed.type == "keyword":
            queries_per_seed.append(expand_with_synonyms([seed.content]))
        else:
            queries_per_seed.append([seed.content])

    # 2) Retrieval
    local_corpus = build_local_corpus_from_env()
    retrieved_docs_all: List[List[Dict]] = []
    for queries in queries_per_seed:
        docs: List[Dict] = []
        es_docs = search_elasticsearch(queries, cfg.retrieval) if cfg.retrieval.elasticsearch_url else []
        if es_docs:
            docs = es_docs
        elif local_corpus:
            docs = fallback_retrieval(queries, corpus=local_corpus, top_k=cfg.retrieval.rerank_k)
        retrieved_docs_all.append(docs)

    # 3) Build KB per seed
    kbs: List[List[Dict]] = [build_kb(docs, max_sentences=cfg.generation.max_context_sentences) for docs in retrieved_docs_all]

    # 4) Topics/subtopics per seed
    topics_all: List[List] = []
    for seed in pipe_in.seeds:
        pairs = generate_topics_and_subtopics(seed.content, cfg.topics)
        topics_all.append(pairs)

    # 5) Generate QAs and 6) Evaluate
    qa_items: List[Dict[str, Any]] = []
    for idx, seed in enumerate(pipe_in.seeds):
        gen = generate_qas_for_seed(
            seed_id=seed.id,
            seed_text=seed.content,
            topic_pairs=topics_all[idx],
            kb=kbs[idx],
            cfg=cfg.generation,
        )
        for qa in gen:
            context_text = "\n".join(e.get("chunk", "") for e in qa["evidence"]) if qa.get("evidence") else ""
            metrics = judge_and_score(answer=qa["answer"], context=context_text)
            if passes_threshold(metrics, cfg.evaluation.min_bleu, cfg.evaluation.min_semantic_sim):
                qa_items.append({**qa, "metrics": metrics})

    # 7) Cap total output if configured
    if cfg.max_total_output is not None and len(qa_items) > cfg.max_total_output:
        qa_items = qa_items[: cfg.max_total_output]

    return {
        "qas": qa_items,
        "diagnostics": {
            "num_seeds": len(pipe_in.seeds),
            "num_outputs": len(qa_items),
            "used_elasticsearch": bool(cfg.retrieval.elasticsearch_url),
            "has_local_corpus": bool(local_corpus),
        },
    }