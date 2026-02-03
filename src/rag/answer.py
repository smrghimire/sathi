from typing import List, Dict

from openai import OpenAI

from .config import settings


def _get_client() -> OpenAI:
    return OpenAI(base_url=settings.llm_base_url, api_key=settings.llm_api_key)


def build_context(chunks: List[Dict]) -> str:
    parts = []
    for c in chunks:
        citation = f"{c.get('path', 'doc')} (Page {c.get('page', 'n/a')})"
        parts.append(f"[SOURCE: {citation}]\n{c['text']}")
    return "\n\n".join(parts)


def answer_query(query: str, chunks: List[Dict]) -> str:
    client = _get_client()
    context = build_context(chunks)

    system = (
        "You are a factual assistant. Use ONLY the provided sources. "
        "If the answer is not in the sources, say you do not know. "
        "Cite sources at the end of each sentence in this format: (DocName, Page X). "
        "Only use page-level citations."
    )

    user = f"Question: {query}\n\nSources:\n{context}"

    resp = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
    )

    return resp.choices[0].message.content
