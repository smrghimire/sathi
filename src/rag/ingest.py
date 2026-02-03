import argparse
import hashlib
import os
from typing import Dict, List

from .chunking import iter_pages_to_chunks
from .config import settings
from .embeddings import embed_texts
from .extract import extract_text_pages
from .index_elastic import ensure_index, bulk_index
from .index_qdrant import ensure_collection, upsert_vectors


def _doc_id(path: str) -> str:
    return hashlib.sha1(path.encode("utf-8")).hexdigest()


def _source_type(path: str) -> str:
    return os.path.splitext(path)[1].lower().lstrip(".")


def iter_files(root: str):
    for dirpath, _, filenames in os.walk(root):
        for fname in filenames:
            path = os.path.join(dirpath, fname)
            yield path


def build_chunks(path: str) -> List[Dict]:
    pages = extract_text_pages(path)
    doc_id = _doc_id(path)
    source_type = _source_type(path)

    chunks = []
    for page_num, chunk in iter_pages_to_chunks(
        pages, settings.chunk_tokens, settings.chunk_overlap
    ):
        if not chunk.text.strip():
            continue
        chunk_id = f"{doc_id}:{page_num}:{chunk.start}"
        chunks.append(
            {
                "doc_id": doc_id,
                "path": path,
                "page": page_num,
                "chunk_id": chunk_id,
                "text": chunk.text,
                "source_type": source_type,
            }
        )
    return chunks


def ingest(input_dir: str, batch_size: int = 64) -> None:
    ensure_index()
    ensure_collection()

    buffer: List[Dict] = []
    for path in iter_files(input_dir):
        try:
            chunks = build_chunks(path)
        except Exception as exc:
            print(f"Skipping {path}: {exc}")
            continue

        for chunk in chunks:
            buffer.append(chunk)
            if len(buffer) >= batch_size:
                _flush(buffer)
                buffer = []

    if buffer:
        _flush(buffer)


def _flush(buffer: List[Dict]) -> None:
    texts = [c["text"] for c in buffer]
    embeddings = embed_texts(texts)
    for c, e in zip(buffer, embeddings):
        c["embedding"] = e

    bulk_index(buffer)
    upsert_vectors(buffer)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Input directory of documents")
    parser.add_argument("--batch", type=int, default=64)
    args = parser.parse_args()

    ingest(args.input, args.batch)


if __name__ == "__main__":
    main()
