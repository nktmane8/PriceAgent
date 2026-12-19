import pytest

from ragapp.evaluation import (
    evaluate_ranking, mean_reciprocal_rank, ndcg_at_k,
    precision_at_k, recall_at_k,
)


def test_precision_recall_for_priceagent_sku_search():
    ranked = ["generic-samsung", "ax100-retailer", "ax100-official", "charger"]
    relevant = {"ax100-retailer", "ax100-official"}
    assert precision_at_k(ranked, relevant, 3) == pytest.approx(2 / 3)
    assert recall_at_k(ranked, relevant, 3) == 1.0


def test_mrr_rewards_first_relevant_result_near_top():
    assert mean_reciprocal_rank(["noise", "AX100", "other"], {"AX100"}) == 0.5
    assert mean_reciprocal_rank(["AX100", "noise"], {"AX100"}) == 1.0


def test_ndcg_rewards_relevant_documents_at_top():
    assert ndcg_at_k(["a", "b", "noise"], {"a", "b"}, 3) == 1.0
    assert 0 < ndcg_at_k(["noise", "a", "b"], {"a", "b"}, 3) < 1.0


def test_metrics_ignore_duplicate_chunk_ids():
    ranked = ["wrong", "AX100", "AX100", "other"]
    assert precision_at_k(ranked, {"AX100"}, 3) == pytest.approx(1 / 3)
    assert mean_reciprocal_rank(ranked, {"AX100"}) == 0.5


def test_no_relevant_results_and_empty_ground_truth_are_safe():
    assert precision_at_k(["a", "b"], {"z"}, 2) == 0.0
    assert recall_at_k(["a", "b"], set(), 2) == 0.0
    assert mean_reciprocal_rank(["a", "b"], {"z"}) == 0.0
    assert ndcg_at_k(["a", "b"], set(), 2) == 0.0


@pytest.mark.parametrize("k", [0, -1, True, 1.5])
def test_metrics_reject_invalid_k(k):
    with pytest.raises(ValueError):
        precision_at_k(["a"], {"a"}, k)


def test_evaluate_ranking_returns_consistent_metric_names():
    assert evaluate_ranking(["AX100", "noise"], {"AX100"}, 2) == {
        "precision@2": 0.5, "recall@2": 1.0, "mrr": 1.0, "ndcg@2": 1.0
    }
