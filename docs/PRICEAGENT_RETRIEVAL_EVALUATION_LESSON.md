# PriceAgent Lesson: Retrieval Evaluation from First Principles

## 1. The business problem

A search system can return results and still be wrong. A buyer searches for the exact PriceAgent product `Samsung AX100`. The top five results may contain generic Samsung phones but miss the AX100 listing. The interface returned results, but the business task failed.

Retrieval evaluation asks: **Did the system find the evidence we expected, and how high did it rank that evidence?**

It evaluates retrieval separately from the LLM answer. This separation helps diagnose whether a bad answer came from finding the wrong evidence or from the model using good evidence incorrectly.

## 2. Who should use it, and when?

- Search/backend engineers compare retrieval algorithms and changes.
- Product/data teams label which documents are relevant to real queries.
- QA engineers turn known expectations into regression tests.
- Architects use aggregate results to decide whether a more complex search stack is justified.

Evaluate before changing chunk sizes, embedding models, BM25 settings, candidate limits or rank fusion. A handful of hand-picked queries is not proof of production quality.

## 3. Create a labelled example

Query: `Samsung AX100 battery`.

A domain reviewer labels:
- `ax100-official`: official AX100 product specification — relevant.
- `ax100-retailer`: retailer AX100 listing — relevant.
- `generic-samsung`: generic Samsung phone — not relevant to exact SKU.
- `charger-review`: unrelated charger review — not relevant.

Ground truth:

```python
relevant_ids = {"ax100-official", "ax100-retailer"}
```

The ground truth must be decided independently of the search engine being evaluated. Define whether relevance means exact SKU, same product family or related category. Those are different labels.

## 4. Four measurements

### Precision@K — how much of the shortlist is useful?

`Precision@K = relevant results in first K / K`.

If the first three results are generic Samsung, AX100 retailer, AX100 official, precision@3 = 2/3. The denominator remains K even if fewer than K results are returned.

Use it when irrelevant results make the shortlist noisy.

### Recall@K — did we find the known relevant evidence?

`Recall@K = relevant results in first K / total known relevant results`.

If two AX100 documents are relevant and both appear in the first three, recall@3 = 2/2 = 1.0.

Use it when missing evidence is costly. Recall depends on a reasonably complete set of relevance labels.

### MRR — how early is the first useful result?

The reciprocal rank of the first relevant result is `1 / rank`. If the first relevant result is position 2, reciprocal rank = 0.5. If it is first, score = 1. If none appears, score = 0.

For multiple queries, MRR is the average reciprocal rank across queries. It focuses on the first useful hit.

### nDCG@K — are useful results near the top?

Discounted Cumulative Gain rewards relevant results more when they appear higher. Normalized DCG divides by the ideal ordering, producing a value from 0 to 1 for binary relevance.

`DCG@K = sum(rel_i / log2(i + 1))`, with i as the one-based rank.
`nDCG@K = DCG@K / ideal_DCG@K`.

Use nDCG when ordering matters and relevance can have grades. This starter implementation uses binary relevance; graded labels can be added later.

## 5. What each metric tells us

| Metric | Main question | Useful when |
|---|---|---|
| Precision@K | Are returned results relevant? | Avoiding noisy shortlists |
| Recall@K | Did we retrieve known relevant evidence? | Avoiding missed evidence |
| MRR | How soon is the first useful result? | Users open the first result |
| nDCG@K | Is the ordering good? | Several results have different usefulness |

No single metric is sufficient. High precision can coexist with poor recall. A system can retrieve all relevant items but rank them too low.

## 6. PriceAgent implementation

Pure metric functions live in `ragapp/evaluation.py`. They do not call Ollama, alter BM25/cosine/RRF, or require network access.

- Input: ordered chunk/document IDs returned by a retriever.
- Ground truth: a set of relevant IDs labelled independently.
- Output: precision@K, recall@K, MRR and nDCG@K.

Duplicate IDs are ignored so the same chunk cannot inflate a score. Invalid K values are rejected. Empty ground truth returns zero for recall and nDCG; treat such a query as a dataset-quality issue during a real evaluation.

## 7. Compare BM25, vector and hybrid retrieval

For every labelled query, capture ordered IDs from:
1. BM25 only.
2. Dense cosine retrieval only.
3. Hybrid RRF.

Calculate the same metrics for each. Keep filters and corpus snapshot identical. Do not change relevance labels between runs. Report per-query results as well as aggregate means; averages can hide a failure on an important SKU.

## 8. Automated tests

Tests cover known precision/recall values, MRR, ideal and inferior nDCG ordering, duplicate IDs, no relevant results, empty ground truth, invalid K and stable metric names.

Run from PowerShell:

```powershell
cd .\apps\price-agent-rag
.\.venv\Scripts\Activate.ps1
python -m pytest -q tests/test_evaluation.py
python -m pytest -q tests
```

Expected: focused evaluation tests and the full RAG suite pass. Record CI results separately from a local Windows run.

## 9. Production considerations

- **Label quality:** define SKU/product-family rules and use domain reviewers.
- **Dataset coverage:** include common queries, rare SKUs, misspellings, brand aliases, country filters, stale records and no-result queries.
- **Leakage:** do not tune on the final holdout set.
- **Aggregation:** report per-query slices; easy high-volume queries must not hide rare-SKU failures.
- **Confidence:** small query sets are noisy. Expand the dataset and compare paired query-level changes.
- **Reproducibility:** version corpus snapshot, chunker, embedding model, filters and relevance labels.
- **Security:** apply tenant and authorization filters before ranking. Metrics never replace access control.
- **Cost:** these deterministic Python metrics need no paid service.

## 10. Exercise

Ranking: `generic-samsung, ax100-retailer, ax100-official, charger-review`.
Relevant IDs: `{ax100-retailer, ax100-official}`.

Calculate precision@3, recall@3, MRR and nDCG@3. Then move `ax100-retailer` to rank 1 and explain which metrics change.

## 11. Completion gate

Before advancing to generation-quality evaluation:
- All evaluation unit tests pass.
- Explain precision versus recall.
- Calculate MRR by hand.
- Explain why nDCG rewards higher positions.
- Describe how human-labelled ground truth is created.
- Understand that retrieval metrics do not measure whether an LLM answer is faithful.
