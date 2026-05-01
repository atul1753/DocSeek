from typing import Iterable

from sentence_transformers import SentenceTransformer

from app.db.models import Document


class DocumentIndexer:
    def __init__(self, model_name: str = "all-mpnet-base-v2"):
        self.model = SentenceTransformer(model_name)

    def embed(self, text: str) -> list[float]:
        return self.model.encode(text, convert_to_numpy=False).tolist()

    def build_documents(self, raw_documents: Iterable[dict]) -> list[Document]:
        documents: list[Document] = []
        for item in raw_documents:
            embedding = self.embed(item["content"])
            documents.append(
                Document(
                    title=item["title"],
                    content=item["content"],
                    metadata=item.get("metadata", {}),
                    embedding=embedding,
                )
            )
        return documents
