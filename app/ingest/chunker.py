import re
from typing import Iterable, List


class TextChunker:
    def chunk(
        self,
        text: str,
        min_words: int = 300,
        max_words: int = 500,
        overlap: int = 50,
    ) -> List[str]:
        normalized = re.sub(r"\s+", " ", text).strip()
        if not normalized:
            return []

        words = normalized.split(" ")
        if len(words) <= max_words:
            return [normalized]

        chunks: List[str] = []
        start = 0
        while start < len(words):
            end = min(len(words), start + max_words)
            chunk_words = words[start:end]
            chunks.append(" ".join(chunk_words).strip())
            if end == len(words):
                break
            start = max(0, end - overlap)

        if chunks and len(chunks[-1].split()) < min_words and len(chunks) > 1:
            last_words = chunks.pop().split()
            chunks[-1] = " ".join(chunks[-1].split() + last_words)

        return chunks
