"""Offline retrieval-quality metrics for labelled search results."""
import math
from collections.abc import Iterable, Sequence
from typing import TypeVar

T = TypeVar("T")


def _validate_k(k: int) -> None:
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer")


def _unique_prefix(ranked_ids: Iterable[T], k: int) -> list[T]:
    _validate_k(k)
    seen: set[T] = set()
    result: list[T] = []
    for item in ranked_ids:
        if item not in seen:
            seen.add(item)
            result.append(item)
            if len(result) == k:
                break
    return result


def precision_at_k(ranked_ids: Sequence[T], relevant_ids: set[T], k: int) -> float:
    """Relevant unique results in top k divided by k."""
    prefix = _unique_prefix(ranked_ids, k)
    return sum(item in relevant_ids for item in prefix) / k


def recall_at_k(ranked_ids: Sequence[T], relevant_ids: set[T], k: int) -> float:
    """Known relevant IDs found in top k divided by all known relevant IDs."""
    if not relevant_ids:
        return 0.0
    prefix = _unique_prefix(ranked_ids, k)
    return sum(item in relevant_ids for item in prefix) / len(relevant_ids)


def mean_reciprocal_rank(ranked_ids: Sequence[T], relevant_ids: set[T]) -> float:
    """Reciprocal rank of the first relevant unique result."""
    for rank, item in enumerate(_unique_prefix(ranked_ids, len(ranked_ids) or 1), start=1):
        if item in relevant_ids:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(ranked_ids: Sequence[T], relevant_ids: set[T], k: int) -> float:
    """Binary-relevance normalized discounted cumulative gain at k."""
    prefix = _unique_prefix(ranked_ids, k)
    dcg = sum(1.0 / math.log2(rank + 1) for rank, item in enumerate(prefix, 1)
              if item in relevant_ids)
    ideal_count = min(len(relevant_ids), k)
    if ideal_count == 0:
        return 0.0
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_count + 1))
    return dcg / idcg


def evaluate_ranking(ranked_ids: Sequence[T], relevant_ids: set[T], k: int = 5) -> dict[str, float]:
    """Calculate the standard top-k metrics for a single labelled query."""
    return {
        f"precision@{k}": precision_at_k(ranked_ids, relevant_ids, k),
        f"recall@{k}": recall_at_k(ranked_ids, relevant_ids, k),
        "mrr": mean_reciprocal_rank(ranked_ids, relevant_ids),
        f"ndcg@{k}": ndcg_at_k(ranked_ids, relevant_ids, k),
    }
