from app.search.hybrid import HybridRetriever


class DummyRepository:
    def __init__(self):
        self.vector_query = None
        self.text_query = None

    def search_with_scores(self, query_embedding, top_k=5, category=None, document_title=None):
        self.vector_query = query_embedding
        return [
            (type("Doc", (), {"id": 1, "title": "A", "content": "vector chunk", "metadata": {"category": "sample", "url": "https://example.com", "document_title": "Doc A"}})(), 0.9),
            (type("Doc", (), {"id": 2, "title": "B", "content": "vector chunk 2", "metadata": {"category": "sample", "url": "https://example.com/b", "document_title": "Doc B"}})(), 0.8),
        ]

    def text_search(self, query, top_k=5, category=None, document_title=None):
        self.text_query = query
        return [
            (type("Doc", (), {"id": 2, "title": "B", "content": "text chunk 2", "metadata": {"category": "sample", "url": "https://example.com/b", "document_title": "Doc B"}})(), 0.7),
            (type("Doc", (), {"id": 3, "title": "C", "content": "text chunk 3", "metadata": {"category": "sample", "url": "https://example.com/c", "document_title": "Doc C"}})(), 0.6),
        ]


class DummyEmbedder:
    def embed_query(self, query: str):
        return [0.1, 0.2, 0.3]


def test_hybrid_retriever_fuses_vector_and_text_ranks():
    repository = DummyRepository()
    retriever = HybridRetriever(repository, embedder=DummyEmbedder(), rrf_k=10)

    response = retriever.search("test query", top_k=3, category="sample", document_title="Doc A")

    assert response["query"] == "test query"
    assert response["top_k"] == 3
    assert len(response["results"]) == 3
    assert response["results"][0]["title"] in {"Doc A", "Doc B", "Doc C"}
    assert repository.text_query == "test query"
    assert repository.vector_query == [0.1, 0.2, 0.3]
