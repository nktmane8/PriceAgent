# PriceAgent Milestone 2 — Embeddings and vector dimensions

This lesson is the first implementation gate in Milestone 2. It changes only the embedding contract. Cosine similarity, BM25 tuning and Reciprocal Rank Fusion are taught and tested in later gates.

## 1. What an embedding is

An embedding model converts text into a numeric vector. A vector is an ordered list of floating-point numbers:

`[0.12, -0.08, 0.31, ...]`

The values are coordinates in a learned semantic space. A human should not interpret an individual coordinate as a word or feature. The model learns a representation in which texts useful for similar tasks tend to have nearby vectors.

Example PriceAgent passages:

- "The battery lasts two days."
- "Battery endurance is approximately 48 hours."
- "The laptop keyboard has comfortable travel."

A retrieval embedding model should usually place the first two passages closer together than either is to the keyboard passage. This is a learned statistical behavior, not a guarantee; validate it on a representative PriceAgent evaluation set.

## 2. What vector dimensions mean

A vector dimension is one coordinate in the model's learned representation. Nomic Embed Text v1.5 normally returns 768 coordinates. Its model family also supports Matryoshka output sizes such as 512, 256, 128 and 64, with a quality/storage trade-off. This PriceAgent integration deliberately starts with the standard 768-dimensional output.

For a 768-dimensional vector:

- one embedding has 768 numeric values;
- one chunk and one query must be represented in the same vector space;
- query and document vectors must have equal dimensions before similarity can be computed;
- every vector stored in one index must use the same model, dimension and preprocessing contract.

Do not mix embeddings from different models or dimensions in the same index. If the embedding model, version, dimension or prefix contract changes, re-embed the indexed chunks before using the new vectors for search.

Approximate raw storage for 768 float32 values is 768 × 4 = 3,072 bytes per chunk, before metadata and database overhead. PriceAgent currently serializes vectors as JSON text in SQLite, so its actual storage footprint is larger.

## 3. Nomic's retrieval task prefixes

Nomic Embed Text expects task instructions as prefixes:

- Document chunk: `search_document: <chunk text>`
- User question: `search_query: <question>`

These are not cosmetic labels. They tell the model which side of a retrieval task it is encoding. PriceAgent now applies the document prefix during ingestion and the query prefix during dense retrieval.

## 4. Existing PriceAgent flow

```text
Ingestion:
source text -> word chunks -> Nomic search_document embedding -> SQLite JSON vector

Search:
user question -> Nomic search_query embedding -> cosine ranking
             -> BM25 ranking -> Reciprocal Rank Fusion
```

Current module ownership:

- `ragapp/llm.py`: calls the local OpenAI-compatible Ollama embeddings endpoint and validates the response.
- `ragapp/ingest.py`: asks for document embeddings before storing chunks.
- `ragapp/store.py`: stores vectors alongside chunk text.
- `ragapp/retrieve.py`: embeds the question with the query prefix and compares it with stored vectors.

The app retains keyword-only behavior if the local embedding endpoint is unavailable during ingestion or retrieval.

## 5. Configuration

From PowerShell, in `apps/price-agent-rag`:

```powershell
ollama pull nomic-embed-text
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_BASE_URL = "http://localhost:11434/v1"
$env:EMBED_MODEL = "nomic-embed-text"
$env:EMBED_DIMENSIONS = "768"
```

The default `EMBED_DIMENSIONS` is 768. Set it explicitly when using a model/runtime that intentionally emits another supported dimension. A wrong setting fails closed: the embedding is rejected instead of being silently stored in a mixed-dimensional index.

Check the local OpenAI-compatible endpoint:

```powershell
$body = @{
  model = "nomic-embed-text"
  input = @("search_document: Battery endurance is approximately 48 hours.")
} | ConvertTo-Json

$result = Invoke-RestMethod -Uri "http://localhost:11434/v1/embeddings" -Method Post -ContentType "application/json" -Body $body
$result.data[0].embedding.Count
```

Expected dimension for the default model output: `768`.

## 6. Automated tests

Run offline tests:

```powershell
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q tests
```

The embedding contract tests mock HTTP; they do not download models or require Ollama. They verify:

1. document prefix is applied to every indexed chunk;
2. query prefix is applied to a search question;
3. endpoint, model and payload are correct;
4. vector count matches input count;
5. each vector has the configured dimension;
6. vectors contain finite numeric values;
7. empty text and unsupported task types are rejected.

A separate local smoke test is required to verify the actual Ollama model output. A mocked test proves our HTTP contract and validation behavior, not model quality.

## 7. Production considerations

- **Model identity:** persist embedding provider, model name/version, dimension and preprocessing version with the index. The current schema does not yet persist this metadata; add it before supporting model upgrades or multiple embedding models.
- **Re-indexing:** never compare vectors from incompatible models. Re-embed all chunks as one controlled migration.
- **Batching:** use bounded batches to avoid oversized requests and memory spikes on large documents.
- **Retries:** retry only transient connection/time-out failures with bounded backoff. Do not retry invalid input or dimension mismatch indefinitely.
- **Degradation:** keyword retrieval can remain available if embeddings are offline, but expose this degraded state through logs/metrics.
- **Privacy:** embeddings can reveal semantic information about source text. Treat vectors with the same access controls and retention rules as the source documents.
- **Evaluation:** build a labelled query-to-relevant-chunk set and measure Recall@k / MRR before changing chunk size or embedding models.

## 8. Gate to the next lesson

Do not move to cosine similarity until:

- the offline PriceAgent test suite passes;
- local Ollama returns 768-dimensional Nomic vectors;
- a document and a semantically equivalent query both produce valid vectors;
- ingestion stores vectors and search can read them without a dimension mismatch.

Next lesson: cosine similarity — derive the dot product and vector norms, then implement dimension-safe ranking with unit tests.
