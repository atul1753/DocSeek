from typing import Iterable, List

from app.db.repository import DocumentRepository


class ChunkRetriever:
    def __init__(self, repository: DocumentRepository):
        self.repository = repository

    def retrieve(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        category: str | None = None,
        document_title: str | None = None,
    ) -> Iterable[dict]:
        results = self.repository.search_with_scores(
            query_embedding,
            top_k=top_k,
            category=category,
            document_title=document_title,
        )
        return [self._serialize(doc, score) for doc, score in results]

    @staticmethod
    def _serialize(document, similarity_score: float) -> dict:
        metadata = document.metadata or {}
        return {
            "title": metadata.get("document_title", document.title),
            "category": metadata.get("category"),
            "url": metadata.get("url"),
            "chunk_text": document.content,
            "similarity_score": round(similarity_score, 6),
        }
