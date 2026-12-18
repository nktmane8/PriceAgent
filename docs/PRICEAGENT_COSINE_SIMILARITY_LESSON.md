# PriceAgent Milestone 2 — Cosine similarity

## Learning objective

Understand how PriceAgent compares a user's query embedding with stored document embeddings, then implement a numerically safer cosine similarity function and test its behavior. This lesson changes dense-vector similarity only. It does not change BM25, Reciprocal Rank Fusion (RRF), FastAPI routes or the database schema.

## 1. Where cosine similarity fits

During ingestion, PriceAgent splits a source into chunks and stores each chunk with its Nomic embedding. During search, it embeds the user's question and compares that query vector with each stored chunk vector.

```text
Document text -> Nomic search_document embedding -> SQLite chunk.embedding
Question      -> Nomic search_query embedding    -> query vector
Query vector + each stored vector -> cosine score -> dense ranking
```

The document and query vectors must come from the same embedding model and compatible vector space. The current Nomic Embed Text v1.5 default output is 768 dimensions.

## 2. Dot product

For vectors A and B with n coordinates:

`A · B = a1*b1 + a2*b2 + ... + an*bn`

Example:

`A = [2, 3]`
`B = [4, 1]`

`A · B = (2*4) + (3*1) = 11`

The dot product grows when vector magnitude grows. It therefore mixes magnitude and directional alignment; it is not by itself a magnitude-independent similarity score.

## 3. Vector magnitude (norm)

Magnitude is the Euclidean length of a vector:

`||A|| = sqrt(a1² + a2² + ... + an²)`

For A = [2, 3]:

`||A|| = sqrt(4 + 9) = sqrt(13) ≈ 3.606`

For B = [4, 1]:

`||B|| = sqrt(16 + 1) = sqrt(17) ≈ 4.123`

## 4. Normalization

A non-zero vector can be normalized to unit length by dividing every coordinate by its magnitude:

`A_unit = A / ||A||`

The normalized vector points in the same direction as the original but has length 1. Cosine similarity is the dot product of the two unit vectors.

Normalization is useful because it removes the effect of vector magnitude. In the implementation we normalize during calculation rather than storing an additional normalized copy.

## 5. Cosine similarity

`cosine(A, B) = (A · B) / (||A|| * ||B||)`

For the example:

`cosine(A, B) = 11 / (sqrt(13) * sqrt(17)) ≈ 0.83205`

Interpretation:
- +1: same direction.
- 0: perpendicular directions.
- -1: opposite directions.

For text embeddings, higher cosine scores often indicate stronger semantic alignment. A cosine score is not a probability, confidence percentage or proof that two passages mean the same thing. The useful threshold depends on the model and your evaluation dataset.

## 6. PriceAgent example

Suppose the knowledge base contains:
- "Phone battery lasts two days."
- "Smartphone battery life is approximately 48 hours."
- "Laptop keyboard has comfortable travel."

The user asks: "How long does the phone run before charging?"

Nomic maps the query and passages into a shared vector space. Dense retrieval compares the query vector against stored chunk vectors and ranks candidates by cosine score. The paraphrased battery passage can rank highly even if the exact words differ.

The embedding model does not guarantee that the best result is correct. Evaluate the rankings with known questions and relevant source chunks.

## 7. Existing implementation and production changes

File: `apps/price-agent-rag/ragapp/retrieve.py`

The `cosine(a, b)` function now:
1. Requires non-empty list/tuple vectors.
2. Requires finite numeric values; booleans and strings are rejected.
3. Requires equal dimensions instead of allowing Python zip() to silently truncate one vector.
4. Computes magnitudes with `math.hypot`.
5. Normalizes each vector before calculating the dot product. This reduces overflow risk for large finite values.
6. Uses `math.fsum` for a more accurate sum of products.
7. Returns 0.0 if either vector is zero because a zero vector has no direction.
8. Clamps tiny floating-point rounding outside [-1, 1].

Dense retrieval skips and logs malformed, corrupt or dimension-incompatible stored vectors instead of failing the entire search. The query vector itself is validated before scanning the index.

### Why use pure Python?

The current PriceAgent knowledge base is a small learning prototype. Pure Python and SQLite avoid paid services and extra dependencies. A brute-force scan is O(N × D), where N is the number of stored chunks and D is the embedding dimension. It is simple and suitable for a small corpus, but eventually becomes slow. Measure latency before adopting an ANN index or PostgreSQL/pgvector.

## 8. Automated test coverage

File: `apps/price-agent-rag/tests/test_rag.py`

Tests cover:
- Identical and same-direction vectors.
- Magnitude invariance.
- Perpendicular and opposite vectors.
- A hand-calculated non-trivial example.
- Zero-vector behavior.
- Empty inputs.
- Dimension mismatch.
- NaN and positive/negative infinity.
- Boolean and string coordinates.
- Large finite values.
- Dense retrieval skipping a corrupt or mismatched stored vector.

Run from the RAG application directory:

```powershell
python -m pytest -q tests
```

Expected: all tests pass. The exact count may change as the project gains tests. These are offline tests; they do not require Ollama to be running.

## 9. Windows local Ollama smoke test

Install Ollama from https://ollama.com/download/windows and ensure it is running. In PowerShell:

```powershell
ollama pull nomic-embed-text
$body = @{
  model = "nomic-embed-text"
  input = @("search_query: How long does the phone run before charging?")
} | ConvertTo-Json

$result = Invoke-RestMethod -Uri "http://localhost:11434/v1/embeddings" -Method Post -ContentType "application/json" -Body $body
$result.data[0].embedding.Count
```

Expected standard output dimension: `768`.

This verifies the real local embedding endpoint. It is separate from the mocked unit tests.

## 10. Acceptance gate

Cosine similarity is complete when:
- the offline RAG suite passes;
- all geometry and invalid-input tests pass;
- dense retrieval skips invalid stored vectors safely;
- the real local Nomic endpoint returns the expected vector dimension;
- existing keyword-only and hybrid retrieval behavior remains covered by regression tests.

Do not change BM25 or RRF until this gate passes.

## Next lesson

BM25: understand tokenization, term frequency, inverse document frequency, document length normalization and SQLite FTS5 ranking. Then test lexical retrieval independently before returning to RRF.
