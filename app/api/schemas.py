from typing import Any

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    source_dir: str = Field("sample_docs", description="Path to the document source folder")
    batch_size: int = Field(32, ge=1, le=1000, description="Number of chunks to write per database batch")
    create_schema: bool = Field(True, description="Create database schema before ingestion")


class IngestResponse(BaseModel):
    status: str
    source_dir: str
    ingested_chunks: int
    message: str


class SearchResult(BaseModel):
    title: str
    category: str | None = None
    url: str | None = None
    chunk_text: str
    similarity_score: float
    vector_score: float | None = None
    text_score: float | None = None


class SearchResponse(BaseModel):
    query: str
    top_k: int
    results: list[SearchResult]


class HealthResponse(BaseModel):
    status: str
    detail: str


class MetricsResponse(BaseModel):
    status: str
    document_count: int
    vector_dimension: int
