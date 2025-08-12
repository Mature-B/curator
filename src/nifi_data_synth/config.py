from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class RetrievalConfig:
    elasticsearch_url: Optional[str] = None
    elasticsearch_index: Optional[str] = None
    top_k: int = 20
    rerank_k: int = 8
    min_score: float = 0.0


@dataclass
class TopicConfig:
    max_topics: int = 5
    max_subtopics_per_topic: int = 3


@dataclass
class GenerationConfig:
    qa_per_seed: int = 5
    max_context_sentences: int = 6
    model: Optional[str] = None
    temperature: float = 0.3


@dataclass
class EvaluationConfig:
    min_bleu: float = 0.15
    min_semantic_sim: float = 0.65
    use_llm_judge: bool = False


@dataclass
class PipelineConfig:
    retrieval: RetrievalConfig = field(default_factory=RetrievalConfig)
    topics: TopicConfig = field(default_factory=TopicConfig)
    generation: GenerationConfig = field(default_factory=GenerationConfig)
    evaluation: EvaluationConfig = field(default_factory=EvaluationConfig)
    seed_language: Optional[str] = "zh"
    random_seed: int = 42
    max_total_output: Optional[int] = None


@dataclass
class SeedItem:
    id: Optional[str]
    type: str
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineInput:
    seeds: List[SeedItem]
    config: PipelineConfig = field(default_factory=PipelineConfig)


@dataclass
class QAItem:
    seed_id: Optional[str]
    topic: str
    subtopic: Optional[str]
    question: str
    answer: str
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)


def _get(d: Dict[str, Any], key: str, default: Any) -> Any:
    v = d.get(key, default)
    return v if v is not None else default


def config_from_dict(d: Dict[str, Any]) -> PipelineConfig:
    retrieval = RetrievalConfig(**_get(d, "retrieval", {}))
    topics = TopicConfig(**_get(d, "topics", {}))
    generation = GenerationConfig(**_get(d, "generation", {}))
    evaluation = EvaluationConfig(**_get(d, "evaluation", {}))
    return PipelineConfig(
        retrieval=retrieval,
        topics=topics,
        generation=generation,
        evaluation=evaluation,
        seed_language=_get(d, "seed_language", "zh"),
        random_seed=int(_get(d, "random_seed", 42)),
        max_total_output=_get(d, "max_total_output", None),
    )


def pipeline_input_from_dict(d: Dict[str, Any]) -> PipelineInput:
    seeds_raw = d.get("seeds", []) or []
    seeds: List[SeedItem] = []
    for s in seeds_raw:
        seeds.append(
            SeedItem(
                id=s.get("id"),
                type=s.get("type", "text"),
                content=s.get("content", ""),
                metadata=s.get("metadata", {}) or {},
            )
        )
    cfg = config_from_dict(d.get("config", {}) or {})
    return PipelineInput(seeds=seeds, config=cfg)