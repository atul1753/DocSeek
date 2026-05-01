from app.search.engine import SemanticSearchEngine


class DummyRepository:
    def __init__(self):
        self.recorded = None

    def search(self, query_embedding, top_k=5):
        self.recorded = (query_embedding, top_k)
        return [
            type("D", (), {"id": 1, "title": "Test", "content": "Test content", "metadata": {}})(),
        ]


def test_search_engine_serializes_results(monkeypatch):
    dummy_repo = DummyRepository()
    engine = SemanticSearchEngine(dummy_repo, model_name="sentence-transformers/all-MiniLM-L6-v2")

    def fake_embed(text):
        return [0.1, 0.2, 0.3]

    monkeypatch.setattr(engine, "embed_query", fake_embed)
    results = engine.search("hello world", top_k=1)

    assert dummy_repo.recorded == ([0.1, 0.2, 0.3], 1)
    assert results == [{"id": 1, "title": "Test", "content": "Test content", "metadata": {}}]
