from typing import Iterable, List

from sqlalchemy import String, cast, func, select
from sqlalchemy.orm import Session

from app.db.models import Document


class DocumentRepository:
    def __init__(self, db_session: Session):
        self.db = db_session

    def create_schema(self):
        Document.metadata.create_all(bind=self.db.get_bind())

    def add_documents(self, documents: Iterable[Document]) -> List[Document]:
        self.db.add_all(documents)
        self.db.commit()
        for document in documents:
            self.db.refresh(document)
        return list(documents)

    def get_document(self, document_id: int) -> Document | None:
        return self.db.get(Document, document_id)

    def count_documents(self) -> int:
        stmt = select(func.count()).select_from(Document)
        result = self.db.execute(stmt).scalar_one()
        return int(result)

    def search(self, query_embedding: list[float], top_k: int = 5) -> List[Document]:
        stmt = (
            select(Document)
            .order_by(Document.embedding.cosine_distance(query_embedding))
            .limit(top_k)
        )
        result = self.db.execute(stmt)
        return [row[0] for row in result.fetchall()]

    def search_with_scores(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        category: str | None = None,
        document_title: str | None = None,
    ) -> List[tuple[Document, float]]:
        similarity_score = Document.embedding.cosine_distance(query_embedding).label("distance")
        stmt = select(Document, similarity_score)

        if category is not None:
            stmt = stmt.where(
                cast(Document.metadata["category"].astext, String) == category
            )

        if document_title is not None:
            stmt = stmt.where(
                cast(Document.metadata["document_title"].astext, String) == document_title
            )

        stmt = stmt.order_by(similarity_score).limit(top_k)
        result = self.db.execute(stmt)
        rows = result.fetchall()
        return [(row[0], 1.0 - float(row[1])) for row in rows]

    def text_search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
        document_title: str | None = None,
    ) -> List[tuple[Document, float]]:
        if not query.strip():
            return []

        ts_query = func.plainto_tsquery("english", query)
        document_vector = func.to_tsvector(
            "english",
            func.concat_ws(" ", Document.title, Document.content),
        )
        relevance_score = func.ts_rank_cd(document_vector, ts_query).label("rank")

        stmt = select(Document, relevance_score).where(document_vector.op("@@")(ts_query))

        if category is not None:
            stmt = stmt.where(
                cast(Document.metadata["category"].astext, String) == category
            )

        if document_title is not None:
            stmt = stmt.where(
                cast(Document.metadata["document_title"].astext, String) == document_title
            )

        stmt = stmt.order_by(relevance_score.desc()).limit(top_k)
        result = self.db.execute(stmt)
        rows = result.fetchall()
        return [(row[0], float(row[1])) for row in rows]
