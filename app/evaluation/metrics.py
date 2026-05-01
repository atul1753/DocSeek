from typing import Iterable


def precision_at_k(relevant_ids: set[int], retrieved_ids: Iterable[int], k: int) -> float:
    retrieved = list(retrieved_ids)[:k]
    if not retrieved:
        return 0.0
    matches = sum(1 for item_id in retrieved if item_id in relevant_ids)
    return matches / len(retrieved)


def recall_at_k(relevant_ids: set[int], retrieved_ids: Iterable[int], k: int) -> float:
    retrieved = set(list(retrieved_ids)[:k])
    if not relevant_ids:
        return 0.0
    return len(retrieved & relevant_ids) / len(relevant_ids)


def reciprocal_rank_at_k(relevant_ids: set[int], retrieved_ids: Iterable[int], k: int) -> float:
    retrieved = list(retrieved_ids)[:k]
    for index, item_id in enumerate(retrieved, start=1):
        if item_id in relevant_ids:
            return 1.0 / index
    return 0.0
