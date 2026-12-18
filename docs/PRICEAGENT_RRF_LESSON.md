# PriceAgent Lesson: Reciprocal Rank Fusion (RRF)

## 1. The business problem

A PriceAgent user searches for "Samsung AX100 battery". We have two ways to find useful product evidence:

- Keyword retrieval (BM25 / SQLite FTS5) finds exact words such as Samsung and AX100.
- Semantic retrieval (embeddings + cosine similarity) can find descriptions with related meaning, even when wording differs.

Each retriever returns its own ordered list. They do not share a score scale. A BM25 score and a cosine score are different measurements; adding them directly is not meaningful.

RRF combines the lists using their **rank positions**, not their raw scores.

## 2. What RRF means

Reciprocal Rank Fusion is a simple rank-aggregation method. "Rank" means a document's position in one result list. "Reciprocal" means one divided by a number.

For a document d:

\[
RRF(d) = \sum_{r \in retrievers} \frac{1}{k + rank_r(d)}
\]

A document missing from a retriever's list contributes zero from that list. The common smoothing constant is k=60. In this implementation ranks start at 1.

The constant prevents the first few positions from creating excessively large differences. It also means that a rank-1 result contributes 1/61, rank 2 contributes 1/62, and so on.

## 3. Work through a PriceAgent example

Suppose the query is "Samsung AX100 battery".

BM25 returns:

| Rank | Product evidence |
|---:|---|
| 1 | Samsung AX100 official listing |
| 2 | Samsung AX100 retailer listing |
| 3 | Samsung A-series battery review |

Semantic search returns:

| Rank | Product evidence |
|---:|---|
| 1 | Samsung AX100 retailer listing |
| 2 | Samsung phone with 5000 mAh battery |
| 3 | Samsung AX100 official listing |

Calculate the fused score for the official listing:

\[
1/(60+1) + 1/(60+3) = 1/61 + 1/63
\]

For the retailer listing:

\[
1/(60+2) + 1/(60+1) = 1/62 + 1/61
\]

The retailer listing ranks slightly higher because it appears near the top in both retrieval lists. RRF rewards agreement between independent retrieval methods.

A result that appears in only one list still receives a score. It is not discarded.

## 4. Why not add BM25 and cosine scores?

BM25 and cosine have different meanings and ranges:

- Cosine similarity is bounded between -1 and 1.
- SQLite FTS5 BM25 uses a lower-is-better ranking value, commonly negative.
- Their magnitudes are not calibrated against each other.

Adding them would require arbitrary scaling and could let one retriever dominate because of its numeric range. RRF avoids that calibration problem by using positions only.

## 5. Who uses RRF and where?

RRF is useful to search engineers and application developers when several retrievers or ranking systems return candidate lists. Examples include:

- Product catalogue search: exact SKU matching plus semantic product descriptions.
- Enterprise search: keyword search plus vector search.
- Documentation assistants: full-text search plus embedding retrieval.
- Search systems that combine results from multiple indexes.

RRF is not required when one retrieval method is already accurate enough. It also does not understand product identity or prove that two records refer to the same SKU.

## 6. Existing PriceAgent implementation

The implementation is in `ragapp/retrieve.py`, inside `search()`. It currently:

1. Requests up to three times k candidates from BM25.
2. Requests up to three times k candidates from dense retrieval.
3. Iterates each list with a zero-based Python index.
4. Adds `1 / (RRF_K + rank + 1)` to each document's accumulated score.
5. Records which retrievers found each document in `via`.
6. Sorts by fused score and returns at most k results.
7. Removes the raw embedding from returned records.

Python's zero-based index is converted to a one-based rank by adding one. With `RRF_K = 60`, the first result contributes `1 / 61`.

The current implementation already has RRF. This lesson validates and explains that implementation; it does not introduce a second fusion implementation or change BM25/cosine.

## 7. Understand the implementation line by line

Conceptually, the core loop is:

```python
for retriever_name, rows in result_lists.items():
    for zero_based_index, document in enumerate(rows):
        contribution = 1 / (60 + zero_based_index + 1)
        fused_score[document["id"]] += contribution
        document_sources[document["id"]].append(retriever_name)
```

- `result_lists`: one ordered list per retriever.
- `document["id"]`: stable chunk identity used to recognize the same chunk across lists.
- `fused_score`: accumulated score for each unique chunk.
- `document_sources`: provenance explaining whether keyword, vector, or both found it.
- `enumerate`: provides the position in the ranked list.

The same chunk must have the same ID in both lists for RRF to recognize it as an overlap. Similar text with different chunk IDs is treated as two separate candidates.

## 8. Tests and what they prove

The RRF tests should validate behavior, not depend on the exact numeric scores emitted by FTS5 or a real embedding model. Deterministic tests can replace BM25 and dense retrieval with known ranked lists.

Required cases:

1. A document ranked highly by both lists receives contributions from both.
2. A document found by only one retriever remains in the result set.
3. The `via` field accurately reports keyword/vector provenance.
4. An empty keyword list does not prevent vector results from appearing.
5. An empty vector list does not prevent keyword results from appearing.
6. Duplicate IDs are fused once, rather than returned twice.
7. The result count respects k.

These are unit tests of fusion logic. They do not prove that the embedding model retrieves semantically correct products or that BM25 relevance is good on a real catalogue.

## 9. Production trade-offs and failure modes

- **Rank truncation:** A relevant document outside each retriever's candidate limit cannot be rescued by fusion. Tune candidate depth using retrieval evaluation.
- **Chunk identity:** If the same evidence is duplicated into different chunk IDs, RRF cannot recognize the overlap.
- **Retriever quality:** RRF combines rankings; it cannot fix two poor retrievers.
- **Retriever count:** Adding many weak retrievers can change ranking behavior. Add a retriever only when evaluation shows value.
- **Filters:** Apply tenant, product and country authorization/filter constraints before fusion. Never rely on an LLM to enforce access control.
- **Ties:** Equal fused scores need deterministic tie-breaking for reproducible behavior.
- **Latency:** Hybrid retrieval waits for both retrieval paths unless deliberately parallelized. Timeouts and graceful degradation matter.
- **No calibrated confidence:** An RRF score is a ranking signal, not a probability that a result is correct.

For PriceAgent, keep price, discount, tax and margin calculations deterministic in Python/SQL. RRF only chooses evidence candidates.

## 10. Run the tests on Windows

From the repository root:

```powershell
cd .\apps\price-agent-rag
.\.venv\Scripts\Activate.ps1
python -m pytest -q tests/test_retrieval_fusion.py
python -m pytest -q tests
```

The first command should report the dedicated fusion tests passing. The second should report the full RAG suite passing. Exact counts may change as later tests are added.

## 11. Exercise

Without looking at the code, explain:

1. Why can we not safely add a BM25 score to a cosine score?
2. What is the RRF contribution for rank 4 when k=60?
3. Why does a document found by both retrievers often move up?
4. What happens if two chunks contain identical text but have different IDs?
5. Does a high RRF score mean the answer is factually correct?

Expected understanding: RRF combines rank positions, not score magnitudes. It rewards documents that appear near the top of multiple lists, but retrieval evaluation and source validation are still necessary.

## 12. Completion gate

Do not move to retrieval evaluation until:
- The RRF tests pass.
- You can calculate a fused score by hand.
- You can explain the difference between raw scores and ranks.
- You can explain what the `via` field tells an operator.
- You understand that RRF is not a confidence score or a factuality guarantee.
