from time import perf_counter

from app.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank_at_k,
)


def generate_evaluation_report(queries: list[dict], search_fn, top_k: int = 5) -> dict:
    report = {
        "queries": [],
        "average_precision": 0.0,
        "average_recall": 0.0,
        "mean_reciprocal_rank": 0.0,
        "average_latency_seconds": 0.0,
    }
    precisions = []
    recalls = []
    mrr_scores = []
    latencies = []

    for item in queries:
        start = perf_counter()
        results = search_fn(item["query"], top_k=top_k)
        latency = perf_counter() - start
        retrieved_ids = [doc["id"] for doc in results]
        relevant_ids = set(item.get("relevant_ids", []))

        precision = precision_at_k(relevant_ids, retrieved_ids, top_k)
        recall = recall_at_k(relevant_ids, retrieved_ids, top_k)
        mrr = reciprocal_rank_at_k(relevant_ids, retrieved_ids, top_k)

        precisions.append(precision)
        recalls.append(recall)
        mrr_scores.append(mrr)
        latencies.append(latency)

        report["queries"].append(
            {
                "query": item["query"],
                "precision": precision,
                "recall": recall,
                "mrr": mrr,
                "latency_seconds": latency,
            }
        )

    report["average_precision"] = sum(precisions) / len(precisions) if precisions else 0.0
    report["average_recall"] = sum(recalls) / len(recalls) if recalls else 0.0
    report["mean_reciprocal_rank"] = sum(mrr_scores) / len(mrr_scores) if mrr_scores else 0.0
    report["average_latency_seconds"] = sum(latencies) / len(latencies) if latencies else 0.0
    return report
