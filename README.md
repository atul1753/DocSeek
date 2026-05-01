# DocSeek

DocSeek is a semantic enterprise search engine designed for document-heavy organizations. It bridges the gap between natural language user intent and the actual content stored across text, markdown, and PDF files.

## Problem Statement

Traditional document search is brittle:

- Business teams use different wording for the same concept.
- Documents contain synonyms, abbreviations, and multiple domain-specific expressions.
- Keyword-based search returns poor recall when phrasing differs.
- Search results are noisy and fail to capture semantic relevance.

DocSeek solves this by combining semantic understanding with exact text search.

## Why Keyword Search Fails

Keyword search is built on exact term matching, which means it often misses the most relevant content when:

- the document uses synonyms instead of query terms
- the query expresses intent rather than literal words
- the relevant information is embedded inside a longer document
- documents are authored by multiple teams with varying terminology

By contrast, DocSeek uses embeddings to capture meaning and hybrid retrieval to preserve keyword precision.

## Architecture

```mermaid
flowchart TD
    A[Document Sources] -->|txt / md / pdf| B[Ingestion Pipeline]
    B --> C[Parser & Metadata Extractor]
    C --> D[Chunker (300-500 word chunks)]
    D --> E[Embedder: all-MiniLM-L6-v2]
    E --> F[PostgreSQL + pgvector]

    Q[User Query] --> G[Query Embedding]
    Q --> H[Keyword Search]
    G --> I[Vector Search]
    H --> I
    I --> J[Reciprocal Rank Fusion]
    J --> K[Search Results]
```

## Tech Stack

- Python 3.12+
- FastAPI
- PostgreSQL + `pgvector`
- `sentence-transformers` (`all-MiniLM-L6-v2`)
- `PyPDF2`
- Docker Compose
- Pydantic for API validation

## Repository Structure

- `app/db` - database / models / repository layer
- `app/ingest` - loader, parser, chunker, embedder, ingestion runner
- `app/search` - query embedding, retrieval, hybrid scoring
- `app/api` - FastAPI endpoints and request/response models
- `app/evaluation` - metrics and evaluator definitions
- `scripts` - DB initialization and seed helpers
- `tests` - unit tests for core functionality

## How to Run Locally

1. Copy environment variables:

   ```bash
   cp .env.example .env
   ```

2. Start the stack with Docker Compose:

   ```bash
   docker-compose up --build
   ```

3. Install Python dependencies locally (optional):

   ```bash
   pip install -r requirements.txt
   ```

4. Run the API locally:

   ```bash
   uvicorn app.api.main:app --host 0.0.0.0 --port 8000
   ```

5. Visit the interactive docs:

   - http://localhost:8000/docs

## Example API Calls

### Health Check

```bash
curl http://localhost:8000/health
```

### Ingest Documents

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_dir": "sample_docs", "batch_size": 32, "create_schema": true}'
```

### Search

```bash
curl "http://localhost:8000/search?q=contract+review+workflow&top_k=5"
```

### Search with Filters

```bash
curl "http://localhost:8000/search?q=onboarding+guide&top_k=5&category=onboarding&document_title=Example+Markdown+Document"
```

### Metrics

```bash
curl http://localhost:8000/metrics
```

## Evaluation Results

The evaluation framework uses `dataset.json` with 20 sample queries and expected relevant document ids. It reports:

- Recall@5
- Precision@5
- MRR (Mean Reciprocal Rank)
- Average latency

To run evaluation:

```bash
python evaluator.py
```

This produces `evaluation_report.md` with query-level performance and aggregate metrics.

## Future Improvements

- Add DOCX / PPTX ingestion support
- Add configurable embedding backends and model selection
- Introduce interactive search UI and relevance feedback
- Improve hybrid retrieval with BM25 + embedding ranking
- Add authentication, authorization, and audit logging
- Add multilingual support and language detection
- Implement fuzzy matching and entity-aware ranking

## Environment Variables

- `POSTGRES_USER` - PostgreSQL username
- `POSTGRES_PASSWORD` - PostgreSQL password
- `POSTGRES_DB` - PostgreSQL database name
- `DATABASE_URL` - SQLAlchemy database URL
