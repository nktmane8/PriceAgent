# PriceAgent Milestone 2 — Embeddings and vector dimensions

This lesson is the first implementation gate in Milestone 2. It changes only the embedding contract. Cosine similarity, BM25 tuning and Reciprocal Rank Fusion are taught and tested in later gates.

## 1. What an embedding is

An embedding model converts text into a numeric vector. A vector is an ordered list of floating-point numbers, for example `[0.12, -0.08, 0.31, ...]`. The values are coordinates in a learned semantic space. A human should not interpret an individual coordinate as a word or feature. Texts useful for similar tasks tend to have nearby vectors, but this is a learned statistical behavior, not a guarantee.

For PriceAgent, "The battery lasts two days" and "Battery endurance is approximately 48 hours" should generally be closer than either is to "The laptop keyboard has comfortable travel." Validate this behavior on a representative evaluation set.

## 2. What vector dimensions mean

A vector dimension is one coordinate in the model's learned representation. Nomic Embed Text v1.5 normally returns 768 coordinates. Its model family also supports Matryoshka output sizes such as 512, 256, 128 and 64, with a quality/storage trade-off. PriceAgent starts with the standard 768-dimensional output.

For a 768-dimensional vector:
- one embedding has 768 numeric values;
- query and document vectors must have equal dimensions and use the same vector space;
- every vector in one index must use the same model, dimension and preprocessing contract.

Do not mix embeddings from different models or dimensions in the same index. If the model, version, dimension or prefix contract changes, re-embed indexed chunks before using the new vectors.

Approximate raw storage for 768 float32 values is 768 × 4 = 3,072 bytes per chunk, before metadata and database overhead. PriceAgent currently serializes vectors as JSON text in SQLite, so actual storage is larger.

## 3. Nomic retrieval prefixes

Nomic Embed Text expects task prefixes:
- Document chunk: `search_document: <chunk text>`
- User question: `search_query: <question>`

These are not cosmetic labels. They identify the role of each input in the retrieval task. PriceAgent applies the document prefix during ingestion and the query prefix during dense retrieval.

## 4. Existing PriceAgent flow

```text
Ingestion:
source text -> word chunks -> Nomic search_document embedding -> SQLite JSON vector

Search:
user question -> Nomic search_query embedding -> cosine ranking
             -> BM25 ranking -> Reciprocal Rank Fusion
```

Module ownership:
- `ragapp/llm.py`: calls the local OpenAI-compatible Ollama embeddings endpoint and validates the response.
- `ragapp/ingest.py`: requests document embeddings before storing chunks.
- `ragapp/store.py`: stores vectors alongside chunk text.
- `ragapp/retrieve.py`: embeds the question with the query prefix and compares it with stored vectors.

The app retains keyword-only behavior if the local embedding endpoint is unavailable.

## 5. Windows configuration

From PowerShell, in `apps/price-agent-rag`:

```powershell
ollama pull nomic-embed-text
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_BASE_URL = "http://localhost:11434/v1"
$env:EMBED_MODEL = "nomic-embed-text"
$env:EMBED_DIMENSIONS = "768"
```

The default `EMBED_DIMENSIONS` is 768. Set it explicitly if using a model/runtime that intentionally emits another supported dimension. A wrong setting fails closed instead of silently storing a mixed-dimensional index.

Check the local endpoint:

```powershell
$body = @{
  model = "nomic-embed-text"
  input = @("search_document: Battery endurance is approximately 48 hours.")
} | ConvertTo-Json

$result = Invoke-RestMethod -Uri "http://localhost:11434/v1/embeddings" -Method Post -ContentType "application/json" -Body $body
$result.data[0].embedding.Count
```

Expected default dimension: `768`.

## 6. Automated tests

```powershell
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q tests
```

The embedding contract tests mock HTTP; they do not download models or require Ollama. They verify document/query prefixes, endpoint payload, vector count, configured dimension, finite numeric values, empty input and unsupported task types.

A separate local smoke test verifies the actual Ollama model output. Mocked tests prove the HTTP contract and validation behavior, not model quality.

## 7. Production considerations

- **Model identity:** persist embedding provider, model name/version, dimension and preprocessing version with the index. Current schema does not yet persist this metadata; add it before supporting model upgrades or multiple embedding models.
- **Re-indexing:** never compare vectors from incompatible models. Re-embed all chunks as one controlled migration.
- **Batching:** use bounded batches to avoid oversized requests and memory spikes.
- **Retries:** retry transient connection/time-out failures with bounded backoff. Do not retry invalid input or dimension mismatch indefinitely.
- **Degradation:** keyword retrieval can remain available if embeddings are offline, but expose degraded state through logs/metrics.
- **Privacy:** embeddings can reveal semantic information about source text. Apply the same access controls and retention rules as the source documents.
- **Evaluation:** build labelled query-to-relevant-chunk examples and measure Recall@k / MRR before changing chunk size or embedding models.

## 8. Gate to the next lesson

Do not move to cosine similarity until:
- the offline PriceAgent test suite passes;
- local Ollama returns 768-dimensional Nomic vectors;
- document and query inputs both produce valid vectors;
- ingestion stores vectors and search reads them without dimension mismatch.

Next lesson: cosine similarity — derive dot product and vector norms, then implement dimension-safe ranking with unit tests.
