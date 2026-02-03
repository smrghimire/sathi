from typing import Iterable, Dict, Any, List

from qdrant_client import QdrantClient
from qdrant_client.http import models

from .config import settings


def get_qdrant() -> QdrantClient:
    return QdrantClient(url=settings.qdrant_url)


def ensure_collection() -> None:
    client = get_qdrant()
    collections = client.get_collections().collections
    if any(c.name == settings.qdrant_collection for c in collections):
        return
    client.create_collection(
        collection_name=settings.qdrant_collection,
        vectors_config=models.VectorParams(
            size=settings.embedding_dim,
            distance=models.Distance.COSINE,
        ),
    )


def upsert_vectors(chunks: Iterable[Dict[str, Any]]) -> None:
    client = get_qdrant()
    points = []
    for chunk in chunks:
        points.append(
            models.PointStruct(
                id=chunk["chunk_id"],
                vector=chunk["embedding"],
                payload={
                    "doc_id": chunk["doc_id"],
                    "path": chunk["path"],
                    "page": chunk["page"],
                    "text": chunk["text"],
                    "source_type": chunk["source_type"],
                    "chunk_id": chunk["chunk_id"],
                },
            )
        )
    if points:
        client.upsert(collection_name=settings.qdrant_collection, points=points)


def vector_search(query_vector: List[float], top_k: int) -> list[dict]:
    client = get_qdrant()
    results = client.search(
        collection_name=settings.qdrant_collection,
        query_vector=query_vector,
        limit=top_k,
    )
    hits = []
    for r in results:
        payload = r.payload
        payload["_score"] = r.score
        hits.append(payload)
    return hits
