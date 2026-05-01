from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from app.db.repository import DocumentRepository
from app.search.query_embedder import QueryEmbedder
from app.search.query_expansion import QueryExpander


@dataclass
class ReciprocalRankFusion:
    k: int = 60

    def fuse(self, ranked_lists: List[List[int]]) -> Dict[int, float]:
        scores: Dict[int, float] = {}
        for ranked_list in ranked_lists:
            for rank, document_id in enumerate(ranked_list, start=1):
                scores[document_id] = scores.get(document_id, 0.0) + 1.0 / (self.k + rank)
        return scores


class HybridRetriever:
    def __init__(
        self,
        repository: DocumentRepository,
        embedder: QueryEmbedder | None = None,
        expander: QueryExpander | None = None,
        rrf_k: int = 60,
    ):
        self.repository = repository
        self.embedder = embedder or QueryEmbedder()
        self.expander = expander or QueryExpander()
        self.rrf = ReciprocalRankFusion(k=rrf_k)

    def search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
        document_title: str | None = None,
    ) -> dict:
        expanded_query = self.expander.expand_query(query)
        query_embedding = self.embedder.embed_query(expanded_query)

        vector_candidates = self.repository.search_with_scores(
            query_embedding,
            top_k=max(top_k, 50),
            category=category,
            document_title=document_title,
        )
        text_candidates = self.repository.text_search(
            expanded_query,
            top_k=max(top_k, 50),
            category=category,
            document_title=document_title,
        )

        fused_scores = self.rrf.fuse([
            [document.id for document, _ in vector_candidates],
            [document.id for document, _ in text_candidates],
        ])

        document_map = {}
        for document, vector_score in vector_candidates:
            document_map[document.id] = {
                "document": document,
                "vector_score": vector_score,
                "text_score": None,
            }

        for document, text_score in text_candidates:
            if document.id not in document_map:
                document_map[document.id] = {
                    "document": document,
                    "vector_score": None,
                    "text_score": text_score,
                }
            else:
                document_map[document.id]["text_score"] = text_score

        results = []
        for document_id, score in sorted(fused_scores.items(), key=lambda item: item[1], reverse=True):
            if len(results) >= top_k:
                break
            pair = document_map[document_id]
            document = pair["document"]
            metadata = document.metadata or {}
            results.append(
                {
                    "title": metadata.get("document_title", document.title),
                    "category": metadata.get("category"),
                    "url": metadata.get("url"),
                    "chunk_text": document.content,
                    "similarity_score": round(score, 6),
                    "vector_score": round(pair["vector_score"], 6) if pair["vector_score"] is not None else None,
                    "text_score": round(pair["text_score"], 6) if pair["text_score"] is not None else None,
                }
            )

        return {
            "query": query,
            "top_k": top_k,
            "results": results,
        }
