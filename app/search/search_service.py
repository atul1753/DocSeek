from typing import Iterable

from app.search.query_embedder import QueryEmbedder
from app.search.query_expansion import QueryExpander
from app.search.retriever import ChunkRetriever


class SearchService:
    def __init__(
        self,
        retriever: ChunkRetriever,
        embedder: QueryEmbedder | None = None,
        expander: QueryExpander | None = None,
    ):
        self.retriever = retriever
        self.embedder = embedder or QueryEmbedder()
        self.expander = expander or QueryExpander()

    def search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
        document_title: str | None = None,
    ) -> dict:
        expanded_query = self.expander.expand_query(query)
        query_embedding = self.embedder.embed_query(expanded_query)
        results = self.retriever.retrieve(
            query_embedding,
            top_k=top_k,
            category=category,
            document_title=document_title,
        )
        return {
            "query": query,
            "top_k": top_k,
            "results": list(results),
        }
