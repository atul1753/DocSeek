from typing import Iterable, List

from sentence_transformers import SentenceTransformer


class Embedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def embed(self, texts: Iterable[str]) -> List[List[float]]:
        items = list(texts)
        embeddings = self.model.encode(items, convert_to_numpy=True, show_progress_bar=False)
        return [embedding.tolist() for embedding in embeddings]

    def embed_text(self, text: str) -> List[float]:
        return self.embed([text])[0]
