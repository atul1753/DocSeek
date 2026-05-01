from app.search.retriever import ChunkRetriever
from app.search.search_service import SearchService


class DummyRepository:
    def __init__(self):
        self.received_embedding = None
        self.received_category = None
        self.received_document_title = None

    def search_with_scores(self, query_embedding, top_k=5, category=None, document_title=None):
        self.received_embedding = query_embedding
        self.received_category = category
        self.received_document_title = document_title
        return [
            (
                type("Doc", (), {
                    "title": "Example Doc",
                    "content": "Chunk content",
                    "metadata": {"category": "sample", "url": "https://example.com", "document_title": "Document Title"},
                })(),
                0.12,
            )
        ]


class DummyEmbedder:
    def embed_query(self, query: str):
        return [0.1, 0.2, 0.3]


def test_chunk_retriever_serializes_document():
    repository = DummyRepository()
    retriever = ChunkRetriever(repository)
    results = list(retriever.retrieve([0.1, 0.2, 0.3], top_k=1))

    assert repository.received_embedding == [0.1, 0.2, 0.3]
    assert results == [
        {
            "title": "Document Title",
            "category": "sample",
            "url": "https://example.com",
            "chunk_text": "Chunk content",
            "similarity_score": 0.88,
        }
    ]


def test_search_service_returns_query_and_results():
    repository = DummyRepository()
    retriever = ChunkRetriever(repository)
    service = SearchService(retriever, embedder=DummyEmbedder())

    response = service.search("test query", top_k=1)

    assert response["query"] == "test query"
    assert response["top_k"] == 1
    assert len(response["results"]) == 1
    assert response["results"][0]["similarity_score"] == 0.88


def test_search_service_passes_optional_filters():
    repository = DummyRepository()
    retriever = ChunkRetriever(repository)
    service = SearchService(retriever, embedder=DummyEmbedder())

    service.search(
        "filtered query",
        top_k=2,
        category="sample",
        document_title="Document Title",
    )

    assert repository.received_category == "sample"
    assert repository.received_document_title == "Document Title"


def test_search_service_expands_query_before_embedding():
    class DummyExpander:
        def __init__(self):
            self.expanded = None

        def expand_query(self, query: str):
            self.expanded = query + " expanded"
            return self.expanded

    repository = DummyRepository()
    retriever = ChunkRetriever(repository)
    expander = DummyExpander()
    service = SearchService(retriever, embedder=DummyEmbedder(), expander=expander)

    service.search("test query", top_k=1)

    assert expander.expanded == "test query expanded"
