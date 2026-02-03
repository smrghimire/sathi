from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import settings
from .retrieve import retrieve
from .rerank import rerank
from .answer import answer_query

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    answer: str
    sources: list


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    candidates = retrieve(req.query)
    top = rerank(req.query, candidates, settings.rerank_top_k)
    answer = answer_query(req.query, top)

    sources = [
        {
            "path": c.get("path"),
            "page": c.get("page"),
            "chunk_id": c.get("chunk_id"),
        }
        for c in top
    ]

    return QueryResponse(answer=answer, sources=sources)
