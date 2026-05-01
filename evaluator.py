import json
from pathlib import Path
from statistics import mean
from time import perf_counter
from typing import Any

from app.db.repository import DocumentRepository
from app.db.session import SessionLocal
from app.evaluation.metrics import precision_at_k, recall_at_k, reciprocal_rank_at_k
from app.search.query_embedder import QueryEmbedder


DATASET_PATH = Path("dataset.json")
REPORT_PATH = Path("evaluation_report.md")
TOP_K = 5


def load_dataset(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def semantic_search_ids(repository: DocumentRepository, embedder: QueryEmbedder, query: str, top_k: int = TOP_K) -> list[int]:
    embedding = embedder.embed_query(query)
    results = repository.search_with_scores(embedding, top_k=top_k)
    return [document.id for document, _ in results]


def evaluate_dataset(dataset: list[dict[str, Any]], repository: DocumentRepository, embedder: QueryEmbedder) -> dict[str, Any]:
    query_reports = []
    precision_scores = []
    recall_scores = []
    mrr_scores = []
    latencies = []

    for item in dataset:
        query = item["query"]
        relevant_ids = set(item.get("relevant_ids", []))

        start = perf_counter()
        retrieved_ids = semantic_search_ids(repository, embedder, query, top_k=TOP_K)
        latency = perf_counter() - start

        precision = precision_at_k(relevant_ids, retrieved_ids, TOP_K)
        recall = recall_at_k(relevant_ids, retrieved_ids, TOP_K)
        mrr = reciprocal_rank_at_k(relevant_ids, retrieved_ids, TOP_K)

        precision_scores.append(precision)
        recall_scores.append(recall)
        mrr_scores.append(mrr)
        latencies.append(latency)

        query_reports.append(
            {
                "query": query,
                "relevant_ids": list(relevant_ids),
                "retrieved_ids": retrieved_ids,
                "precision": precision,
                "recall": recall,
                "mrr": mrr,
                "latency_seconds": latency,
            }
        )

    return {
        "query_count": len(dataset),
        "top_k": TOP_K,
        "average_precision": mean(precision_scores) if precision_scores else 0.0,
        "average_recall": mean(recall_scores) if recall_scores else 0.0,
        "mean_reciprocal_rank": mean(mrr_scores) if mrr_scores else 0.0,
        "average_latency_seconds": mean(latencies) if latencies else 0.0,
        "queries": query_reports,
    }


def render_markdown_report(report: dict[str, Any], path: Path) -> None:
    lines = [
        "# DocSeek Evaluation Report",
        "",
        "## Summary",
        "",
        f"- Query count: {report['query_count']}",
        f"- Top-K: {report['top_k']}",
        f"- Recall@{report['top_k']}: {report['average_recall']:.4f}",
        f"- Precision@{report['top_k']}: {report['average_precision']:.4f}",
        f"- MRR@{report['top_k']}: {report['mean_reciprocal_rank']:.4f}",
        f"- Average latency: {report['average_latency_seconds']:.4f} seconds",
        "",
        "## Query-level Results",
        "",
        "| Query | Precision | Recall | MRR | Latency (s) | Relevant IDs | Retrieved IDs |",
        "|---|---|---|---|---|---|---|",
    ]

    for row in report["queries"]:
        lines.append(
            "| {} | {:.4f} | {:.4f} | {:.4f} | {:.4f} | {} | {} |".format(
                row["query"].replace("|", "\\|"),
                row["precision"],
                row["recall"],
                row["mrr"],
                row["latency_seconds"],
                row["relevant_ids"],
                row["retrieved_ids"],
            )
        )

    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset file not found: {DATASET_PATH}")

    dataset = load_dataset(DATASET_PATH)
    embedder = QueryEmbedder()

    with SessionLocal() as session:
        repository = DocumentRepository(session)
        report = evaluate_dataset(dataset, repository, embedder)

    render_markdown_report(report, REPORT_PATH)
    print(f"Evaluation complete. Report written to {REPORT_PATH}")


if __name__ == "__main__":
    main()
