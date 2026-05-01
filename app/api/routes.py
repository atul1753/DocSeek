from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_document_repository
from app.api.schemas import (
    HealthResponse,
    IngestRequest,
    IngestResponse,
    MetricsResponse,
    SearchResponse,
)
from app.db.repository import DocumentRepository
from app.ingest.ingest_runner import IngestRunner
from app.search.retriever import ChunkRetriever
from app.search.search_service import SearchService

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", detail="DocSeek API is running")


@router.post("/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest) -> IngestResponse:
    runner = IngestRunner(source_dir=request.source_dir, batch_size=request.batch_size)
    try:
        ingested_chunks = runner.run(create_schema=request.create_schema)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return IngestResponse(
        status="success",
        source_dir=request.source_dir,
        ingested_chunks=ingested_chunks,
        message=f"Ingested {ingested_chunks} semantic chunks.",
    )


@router.get("/search", response_model=SearchResponse)
def search(
    q: str = Query(..., min_length=1, description="Natural language search query"),
    top_k: int = Query(5, ge=1, le=20, description="Number of results to return"),
    category: str | None = Query(None, description="Optional category filter"),
    document_title: str | None = Query(None, description="Optional document title filter"),
    repository: DocumentRepository = Depends(get_document_repository),
) -> SearchResponse:
    retriever = ChunkRetriever(repository)
    search_service = SearchService(retriever=retriever)
    try:
        results = search_service.search(
            q,
            top_k=top_k,
            category=category,
            document_title=document_title,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return SearchResponse(**results)


@router.get("/metrics", response_model=MetricsResponse)
def metrics(repository: DocumentRepository = Depends(get_document_repository)) -> MetricsResponse:
    try:
        document_count = repository.count_documents()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    return MetricsResponse(
        status="ok",
        document_count=document_count,
        vector_dimension=384,
    )
