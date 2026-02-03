from typing import List, Dict

from sentence_transformers import CrossEncoder

from .config import settings

_reranker = None


def _get_reranker() -> CrossEncoder:
    global _reranker
    if _reranker is None:
        _reranker = CrossEncoder(settings.reranker_model)
    return _reranker


def rerank(query: str, candidates: List[Dict], top_k: int) -> List[Dict]:
    reranker = _get_reranker()
    pairs = [(query, c["text"]) for c in candidates]
    scores = reranker.predict(pairs)
    for c, s in zip(candidates, scores):
        c["_rerank"] = float(s)
    return sorted(candidates, key=lambda x: x["_rerank"], reverse=True)[:top_k]
