from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    data_dir: str = "./data"

    es_url: str = "http://localhost:9200"
    es_index: str = "rag_chunks"

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "rag_chunks"

    embedding_model: str = "BAAI/bge-large-en-v1.5"
    embedding_dim: int = 1024

    reranker_model: str = "BAAI/bge-reranker-large"

    llm_base_url: str = "http://localhost:8001/v1"
    llm_api_key: str = "local-api-key"
    llm_model: str = "Qwen2.5-72B-Instruct"

    chunk_tokens: int = 800
    chunk_overlap: int = 120

    ocr_lang: str = "en"

    bm25_top_k: int = 100
    vector_top_k: int = 100
    rerank_top_k: int = 10

    class Config:
        env_file = ".env"


settings = Settings()
