from typing import List, Dict

from .config import settings
from .embeddings import embed_texts
from .index_elastic import bm25_search
from .index_qdrant import vector_search


def _rrf_merge(bm25_hits: List[Dict], vector_hits: List[Dict], k: int = 60) -> List[Dict]:
    scores = {}
    items = {}

    for rank, hit in enumerate(bm25_hits, start=1):
        cid = hit["chunk_id"] if "chunk_id" in hit else hit.get("id")
        if cid is None:
            cid = hit.get("chunk_id")
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
        items[cid] = hit

    for rank, hit in enumerate(vector_hits, start=1):
        cid = hit.get("chunk_id")
        if cid is None:
            cid = hit.get("id")
        scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
        items[cid] = hit

    merged = []
    for cid, score in scores.items():
        item = items[cid]
        item["_rrf"] = score
        merged.append(item)

    return sorted(merged, key=lambda x: x["_rrf"], reverse=True)


def retrieve(query: str) -> List[Dict]:
    bm25_hits = bm25_search(query, settings.bm25_top_k)
    query_vec = embed_texts([query])[0]
    vector_hits = vector_search(query_vec, settings.vector_top_k)

    merged = _rrf_merge(bm25_hits, vector_hits)
    return merged
