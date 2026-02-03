from dataclasses import dataclass
from typing import Iterable, List


@dataclass
class Chunk:
    text: str
    start: int
    end: int


def chunk_text(text: str, chunk_tokens: int, overlap: int) -> List[Chunk]:
    words = text.split()
    if not words:
        return []

    chunks: List[Chunk] = []
    start = 0
    while start < len(words):
        end = min(start + chunk_tokens, len(words))
        chunk_words = words[start:end]
        chunks.append(Chunk(text=" ".join(chunk_words), start=start, end=end))
        if end == len(words):
            break
        start = max(0, end - overlap)
    return chunks


def iter_pages_to_chunks(pages: Iterable[str], chunk_tokens: int, overlap: int):
    for page_index, page_text in enumerate(pages, start=1):
        for chunk in chunk_text(page_text, chunk_tokens, overlap):
            yield page_index, chunk
