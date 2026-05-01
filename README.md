# DocSeek

**Semantic Enterprise Document Search using Embeddings, PostgreSQL + pgvector, and FastAPI**

DocSeek is a production-style semantic retrieval system that enables natural language search over large document collections. Instead of relying only on keyword matching, DocSeek uses vector embeddings to understand query meaning and retrieve relevant documents even when wording differs.

This project demonstrates practical skills in:

* Information Retrieval (IR)
* NLP embeddings
* Vector databases
* Backend systems engineering
* Evaluation methodology
* Reproducible local deployment

---

# Why DocSeek?

Traditional keyword search struggles with:

* Synonyms (`vacation` vs `leave policy`)
* Natural language questions
* Conceptual similarity
* Large heterogeneous document sets

DocSeek solves this through semantic retrieval using dense embeddings and vector similarity search.

---

# Key Features

* Natural language semantic search
* PostgreSQL + pgvector vector storage
* Document chunking pipeline
* Metadata filtering (category, title)
* Hybrid retrieval (keyword + semantic)
* REST API using FastAPI
* Evaluation metrics (Recall@K, MRR, latency)
* Fully runnable locally with Docker

---

# System Architecture

```text
Documents
   ↓
Parsing / Chunking
   ↓
Embedding Generation
   ↓
PostgreSQL + pgvector

User Query
   ↓
Query Embedding
   ↓
Vector Retrieval
   ↓
Ranking / Filtering
   ↓
Search Results
```

---

# Repository Structure

```text
docseek/
│
├── app/
│   ├── api/
│   ├── db/
│   ├── ingest/
│   ├── search/
│   ├── evaluation/
│   └── utils/
│
├── scripts/
├── sample_docs/
├── tests/
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

# Tech Stack

* Python 3.11+
* FastAPI
* PostgreSQL
* pgvector
* sentence-transformers
* SQLAlchemy
* Docker Compose

---

# Local Setup

## 1. Clone Repository

```bash
git clone https://github.com/<your-username>/docseek.git
cd docseek
```

---

## 2. Start PostgreSQL + pgvector

```bash
docker compose up -d
```

This starts a local PostgreSQL database with pgvector enabled.

---

## 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Ingest Sample Documents

```bash
python scripts/ingest_runner.py
```

This will:

* Read documents from `sample_docs/`
* Chunk text
* Generate embeddings
* Store vectors in PostgreSQL

---

## 5. Run API Server

```bash
uvicorn app.api.server:app --reload
```

Server runs at:

```text
http://localhost:8000
```

Swagger docs:

```text
http://localhost:8000/docs
```

---

# Example Usage

## Search Query

```bash
curl "http://localhost:8000/search?q=contractor leave policy"
```

---

## Example Response

```json
{
  "query": "contractor leave policy",
  "results": [
    {
      "title": "HR Leave Handbook",
      "category": "HR",
      "url": "/docs/hr_leave.pdf",
      "score": 0.91,
      "snippet": "Contractors are eligible for..."
    },
    {
      "title": "Employee Benefits Policy",
      "category": "HR",
      "url": "/docs/benefits.pdf",
      "score": 0.86,
      "snippet": "Paid leave eligibility..."
    }
  ]
}
```

---

# Search API

## GET /search

Parameters:

| Parameter | Type   | Description              |
| --------- | ------ | ------------------------ |
| q         | string | Natural language query   |
| top_k     | int    | Number of results        |
| category  | string | Optional category filter |

Example:

```bash
curl "http://localhost:8000/search?q=pnl reporting&category=finance"
```

---

# Evaluation

Run benchmark suite:

```bash
python app/evaluation/evaluator.py
```

Metrics reported:

* Recall@5
* Precision@5
* MRR
* Average latency

## Sample Results

| Metric      | Score  |
| ----------- | ------ |
| Recall@5    | 0.88   |
| Precision@5 | 0.74   |
| MRR         | 0.81   |
| Avg Latency | 124 ms |

---

# Example Categories

* HR
* Finance
* Legal
* Operations
* Engineering
* Compliance

---

# Design Decisions

## Why PostgreSQL + pgvector?

* Production-friendly
* Strong metadata filtering
* ACID guarantees
* Easy local deployment
* Great balance between SQL + vectors

## Why sentence-transformers?

* Fast local inference
* Strong semantic quality
* No cloud dependency

---

# Extensibility

DocSeek is modular and supports:

* AWS Titan embeddings via Bedrock
* OpenSearch / Elasticsearch backend
* Cross-encoder reranking
* Real-time ingestion pipelines
* Multi-tenant search

---

# Future Improvements

* Query rewriting / expansion
* Personalized ranking
* Feedback learning loop
* Streaming document ingestion
* RAG answer generation layer

---

# Why This Project Matters

DocSeek demonstrates how modern retrieval systems can bridge the gap between user intent and enterprise knowledge repositories using scalable semantic search techniques.

---

# Author

Atul Kumar

---

# License

MIT
