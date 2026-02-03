from typing import Iterable, Dict, Any

from elasticsearch import Elasticsearch, helpers

from .config import settings


def get_es() -> Elasticsearch:
    return Elasticsearch(settings.es_url)


def ensure_index() -> None:
    es = get_es()
    if es.indices.exists(index=settings.es_index):
        return
    mapping = {
        "mappings": {
            "properties": {
                "doc_id": {"type": "keyword"},
                "path": {"type": "keyword"},
                "page": {"type": "integer"},
                "chunk_id": {"type": "keyword"},
                "text": {"type": "text"},
                "source_type": {"type": "keyword"},
            }
        }
    }
    es.indices.create(index=settings.es_index, body=mapping)


def bulk_index(chunks: Iterable[Dict[str, Any]]) -> None:
    es = get_es()
    actions = []
    for chunk in chunks:
        actions.append(
            {
                "_index": settings.es_index,
                "_id": chunk["chunk_id"],
                "_source": chunk,
            }
        )
    if actions:
        helpers.bulk(es, actions)


def bm25_search(query: str, top_k: int) -> list[dict]:
    es = get_es()
    resp = es.search(
        index=settings.es_index,
        size=top_k,
        query={"match": {"text": query}},
    )
    hits = []
    for hit in resp["hits"]["hits"]:
        source = hit["_source"]
        source["_score"] = hit["_score"]
        hits.append(source)
    return hits
