from typing import Iterable

from sentence_transformers import SentenceTransformer

from app.db.repository import DocumentRepository


class SemanticSearchEngine:
    def __init__(self, repository: DocumentRepository, model_name: str = "all-mpnet-base-v2"):
        self.repository = repository
        self.model = SentenceTransformer(model_name)

    def embed_query(self, query: str) -> list[float]:
        return self.model.encode(query, convert_to_numpy=False).tolist()

    def search(self, query: str, top_k: int = 5) -> Iterable[dict]:
        embedding = self.embed_query(query)
        documents = self.repository.search(embedding, top_k=top_k)
        return [self._serialize(doc) for doc in documents]

    @staticmethod
    def _serialize(document) -> dict:
        return {
            "id": document.id,
            "title": document.title,
            "content": document.content,
            "metadata": document.metadata,
        }
