# PriceAgent Lesson: BM25 and SQLite FTS5 — from zero to production

**Stage:** Milestone 2C  
**Prerequisites:** Understand what a document/chunk is. Cosine similarity is a separate retrieval technique; you do not need to know its mathematics to learn BM25.  
**Goal:** Understand how PriceAgent finds exact words, brand names, model numbers and SKU identifiers, and how SQLite ranks the matching chunks.  
**Cost:** ₹0. Uses SQLite FTS5 already included with the Python SQLite build used by the application. No external search service or package is added.

## 1. Start with the business problem

A retailer has thousands of product records and competitor observations. A user asks:

> Find the Samsung AX100 listing and its battery information.

Possible stored chunks:

| Chunk | Text |
|---|---|
| A | Samsung AX100 smartphone, 5000 mAh battery |
| B | Samsung AX200 smartphone, 4500 mAh battery |
| C | Dell laptop, 16 GB RAM and 512 GB SSD |

We want A first. B may be a secondary result because it shares Samsung and battery terms. C should not match this query.

This is a **lexical search** problem: search by words and rank the documents that contain those words.

## 2. What is lexical search?

Lexical search compares the words in a query with the words in stored text. It does not know that "long-lasting power" means something similar to "battery life". It is strongest when the user knows a word, brand, model, specification or SKU.

Use lexical search for:
- SKU and model identifiers such as AX100, SM-A556E or XPS-15.
- Brand and retailer names.
- Exact technical terms such as 5000 mAh, OLED or USB-C.
- Error codes, product codes and part numbers.

Do not rely on lexical search alone when users frequently describe the same concept with different wording.

## 3. What is an inverted index?

A naive search scans every chunk for every query. That is expensive as the corpus grows.

An inverted index stores the reverse mapping: **term -> documents containing the term**.

Example corpus:

| Chunk | Text |
|---|---|
| A | Samsung AX100 phone battery |
| B | Samsung AX200 phone camera |
| C | Dell laptop battery |

The conceptual index is:

| Term | Posting list (chunk IDs) |
|---|---|
| samsung | A, B |
| ax100 | A |
| ax200 | B |
| phone | A, B |
| battery | A, C |
| dell | C |
| laptop | C |

When the user searches for battery, the engine can go directly to A and C instead of scanning every stored chunk.

SQLite FTS5 creates and maintains the full-text index. PriceAgent's `store.py` declares:

```sql
CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts
USING fts5(text, content='chunks', content_rowid='id');
```

This is an **external-content FTS5 table**. The actual text remains in `chunks`; FTS5 stores the search index and uses `chunks.id` as its row identifier.

## 4. How PriceAgent keeps the index in sync

The existing `store.py` has triggers:

- After inserting a chunk, `chunks_ai` inserts its row ID and text into `chunks_fts`.
- After deleting a chunk, `chunks_ad` sends FTS5 its special delete command and the old row ID/text.
- Deleting a document cascades to its chunks because the connection enables foreign keys.

This matters because a stale search index can return deleted product information or miss newly ingested content.

The current schema has insert and delete triggers. If a future feature updates chunk text in place, it must also maintain the FTS index correctly; do not add direct chunk updates without a corresponding index-maintenance strategy.

## 5. Term frequency (TF)

Term frequency is the number of times a query term occurs in a document.

Example:

- Chunk A: `AX100 battery`
- Chunk B: `AX100 battery battery battery`

For a search for battery, B has a higher term frequency. Repeated occurrences can indicate relevance, but the benefit must be controlled. Otherwise, a document could rank first simply by repeating a word many times.

BM25 uses a saturation function: increasing term frequency helps, but each additional occurrence contributes less than the previous one.

## 6. Inverse document frequency (IDF)

Document frequency is the number of documents containing a term.

- `phone` may occur in 900 of 1,000 product chunks.
- `AX100` may occur in only 2 of 1,000 chunks.

The rare SKU is more useful for distinguishing one product from another. IDF gives more weight to rare terms and less weight to common terms.

Conceptual intuition:
- High document frequency -> low discriminating value.
- Low document frequency -> high discriminating value.

SQLite FTS5's BM25 implementation computes an IDF-like weight for each query term. It clamps negative IDF values to a small positive value so common terms do not produce a negative term weight. The exact implementation details are SQLite-specific.

## 7. Document-length normalization

A 2,000-word review has more opportunities to contain the word battery than a 20-word product listing. Comparing raw term counts would unfairly favor long documents.

BM25 adjusts term frequency based on document length relative to the average length of documents in the indexed collection.

In SQLite FTS5's default BM25 configuration:
- (k_1 = 1.2) controls term-frequency saturation.
- (b = 0.75) controls document-length normalization.

A higher (b) means document length has more influence. These are defaults in FTS5's BM25 function; they are not application environment variables in this project.

## 8. BM25 in one formula

A common BM25 form is:

```text
score(D, Q) = sum over query terms:
    IDF(term) *
    [ TF(term, D) * (k1 + 1) ] /
    [ TF(term, D) + k1 * (1 - b + b * |D| / avgdl) ]
```

Where:
- (D) is one document/chunk.
- (Q) is the query.
- (TF(term,D)) is the term count in that chunk.
- (|D|) is the chunk length.
- (avgdl) is the average chunk length.
- (k_1) controls saturation.
- (b) controls length normalization.

**Important SQLite FTS5 difference:** FTS5 returns the negative of this relevance score. Therefore, a better match has a more negative value. PriceAgent correctly orders with `ORDER BY bm25(chunks_fts)` in ascending order. Do not reverse this sort direction.

## 9. Trace the actual PriceAgent implementation

Open these files in this order:

1. `apps/price-agent-rag/ragapp/store.py` — FTS5 table and triggers.
2. `apps/price-agent-rag/ragapp/retrieve.py` — query preparation and ranking.
3. `apps/price-agent-rag/tests/test_rag.py` — behavior and edge-case tests.

Current flow:

1. `fts_query()` lowercases user text and extracts word tokens.
2. It removes configured stop words and one-character tokens.
3. It quotes each token and joins them with OR. This prevents raw user text from injecting FTS operators.
4. `bm25()` runs `chunks_fts MATCH ?`.
5. It joins the FTS row ID back to `chunks` and `docs` to return text and source metadata.
6. Product and country filters are applied in SQL.
7. `ORDER BY bm25(chunks_fts)` ranks the best lexical matches first.
8. `LIMIT` restricts the number of returned chunks.

The query uses OR semantics: a chunk can match any retained query token. It does not require every query word to be present.

### Why SKU punctuation needs attention

The query parser uses a word-token regular expression. A query like `SKU-AX100` is split into tokens such as `sku` and `ax100`. SQLite FTS5's tokenizer also processes punctuation. This is useful for common hyphenated identifiers, but it is not a guarantee of exact identifier equality.

For strict SKU identity, use a normalized SKU database column and an exact SQL predicate. Full-text search should help discover evidence, not replace product identity rules.

## 10. What the tests prove

The BM25 tests use a real SQLite FTS5 index created by the project's test fixture. They do not call an LLM and do not need Ollama.

The test cases cover:
- Hyphenated SKU query finds the matching SKU chunk.
- Higher term frequency affects ranking.
- A short document ranks ahead of a much longer document when both contain the same query term.
- A rare SKU term improves relevance.
- Empty, stop-word-only and punctuation-only queries return no results.
- Zero or negative limits return no results.
- Deleting a document removes its chunks from the FTS index.
- Existing product/country filters and FTS query-injection tests remain in place.

A passing test proves the behavior of this small controlled dataset. It does not prove that BM25 will always rank every real-world query correctly. Real retrieval quality needs a labelled query/document evaluation set.

## 11. Run the tests on Windows

From PowerShell:

```powershell
cd .\apps\price-agent-rag
.\.venv\Scripts\Activate.ps1
python -m pytest -q tests/test_rag.py -k bm25
python -m pytest -q tests
```

Expected result: all selected BM25 tests pass, followed by the full RAG suite. The exact number of tests may increase as later milestones add coverage.

If the command says FTS5 is unavailable, inspect the Python distribution and SQLite build. Do not install a paid search engine to work around it; use a Python build that includes SQLite FTS5.

## 12. Production trade-offs and limitations

**Advantages**
- SQLite FTS5 is embedded, free and requires no separate service.
- Index lookup is much faster than scanning every text chunk for common search workloads.
- BM25 is interpretable and works well for exact identifiers and terminology.
- The current index is maintained transactionally with insert/delete triggers.

**Limitations**
- FTS5's tokenizer may split punctuation in product codes. Exact SKU identity belongs in structured columns.
- Stop-word removal and the two-character minimum can drop meaningful short identifiers. Review this policy against the actual SKU catalogue before production.
- Current `fts_query()` uses OR. Broad queries can return loosely related results.
- The index is local to one SQLite database. It is not a distributed search cluster.
- BM25 scores are ranking signals, not probabilities and not directly comparable across unrelated queries.
- Search relevance depends on chunking, tokenization, corpus composition and metadata quality.

**Operational checks**
- Verify insert and delete index maintenance.
- Back up the SQLite database consistently.
- Measure index size and query latency with representative catalogue data.
- Track no-result rate and whether the correct SKU appears in top-k.
- Keep deterministic SKU/price lookups in SQL; do not ask an LLM to infer exact prices from fuzzy text matches.

## 13. Lesson exercise

Without copying the answer:
1. Explain why an inverted index maps a term to chunk IDs.
2. Which term should have higher IDF in a typical catalogue: `phone` or `AX100`? Why?
3. Why should a 2,000-word review not automatically beat a 20-word product listing?
4. What does a more negative SQLite FTS5 BM25 score mean?
5. Why should exact SKU validation still use a structured field?
6. Add a test where the query contains one common term and one rare model term. Explain which document should rank first.

**Completion gate:** You can explain all six answers, run the BM25 tests and full RAG suite, and show that deleting a document removes it from keyword search. Only after this gate passes should the next lesson introduce Reciprocal Rank Fusion.

## 14. What comes next

The next lesson is Reciprocal Rank Fusion (RRF). It combines the *rank positions* from BM25 and cosine similarity. It does not add the raw BM25 score to the cosine score because those scores have different scales and meanings. RRF remains out of scope until the BM25 acceptance gate passes.
