from typing import Iterable

from app.db.models import Document
from app.db.repository import DocumentRepository
from app.db.session import SessionLocal
from app.ingest.chunker import TextChunker
from app.ingest.embedder import Embedder
from app.ingest.loader import DocumentLoader


class IngestRunner:
    def __init__(self, source_dir: str = "sample_docs", batch_size: int = 32):
        self.source_dir = source_dir
        self.batch_size = batch_size
        self.loader = DocumentLoader(source_dir)
        self.chunker = TextChunker()
        self.embedder = Embedder()

    def run(self, create_schema: bool = True) -> int:
        documents = []
        total_ingested = 0

        with SessionLocal() as session:
            repository = DocumentRepository(session)
            if create_schema:
                repository.create_schema()

            for raw_doc in self.loader.load_documents():
                chunks = self.chunker.chunk(raw_doc["content"])
                embeddings = self.embedder.embed(chunks)
                documents.extend(self._build_documents(raw_doc, chunks, embeddings))

                if len(documents) >= self.batch_size:
                    repository.add_documents(documents)
                    total_ingested += len(documents)
                    documents = []

            if documents:
                repository.add_documents(documents)
                total_ingested += len(documents)

        return total_ingested

    def _build_documents(self, raw_doc: dict, chunks: list[str], embeddings: list[list[float]]) -> list[Document]:
        chunk_documents = []
        document_metadata = dict(raw_doc["metadata"])
        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings), start=1):
            metadata = dict(document_metadata)
            metadata["chunk_index"] = index
            metadata["chunk_count"] = len(chunks)
            metadata["document_title"] = raw_doc["title"]
            chunk_documents.append(
                Document(
                    title=raw_doc["title"],
                    content=chunk,
                    metadata=metadata,
                    embedding=embedding,
                )
            )
        return chunk_documents
