# SATHI (Self-Hosted RAG: PaddleOCR + Elasticsearch + Qdrant)

This is a production-ready skeleton for a self-hosted RAG system with:
- PaddleOCR for scanned PDFs and images
- Elasticsearch for keyword/BM25 search
- Qdrant for vector search
- SentenceTransformers for embeddings and reranking
- FastAPI for a query API

## Quick Start

1. Create a virtualenv and install dependencies.
2. Install the correct PaddlePaddle GPU build for your CUDA version.
3. Install `poppler` for `pdf2image` if you plan to OCR PDFs.
4. Start Qdrant and Elasticsearch (Docker Compose provided).
5. Configure `.env` from `.env.example`.
6. Run ingestion, then run the API.

## Commands

```bash
# Start services
docker compose up -d

# Ingest documents from data/input
PYTHONPATH=src python -m rag.ingest --input data/input

# Run API
PYTHONPATH=src uvicorn rag.api:app --host 0.0.0.0 --port 8000
```

## Notes
- OCR is only used when PDF text extraction is empty or when file is an image.
- Page-level citation is supported via `page` in metadata.
- This is a minimal baseline that you can scale and harden.
