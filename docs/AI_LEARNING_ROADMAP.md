# PriceAgent AI learning and implementation roadmap

This roadmap extends the existing `apps/price-agent-rag` application. It is not a second RAG implementation. The complete topic-by-topic curriculum is in [GENAI_COMPLETE_STUDY_GUIDE.md](GENAI_COMPLETE_STUDY_GUIDE.md).

## Target architecture

- **RAG application:** ingest permitted product specifications, reviews, competitor observations and reports; chunk and index them; retrieve evidence; cite source documents.
- **GenAI runtime:** local open-weight instruction model through Ollama's OpenAI-compatible endpoint.
- **Embeddings:** Nomic Embed Text creates document and query vectors. The app supports keyword-only or hybrid BM25 + cosine retrieval.
- **Business intelligence:** calculate price deltas, percentage changes, moving averages and margin impact deterministically in Python/SQL. Use the LLM to explain verified results, not invent arithmetic.
- **Reusable platform:** keep ingestion, chunking, embeddings, retrieval, generation, citation validation and evaluation reusable.

## Milestone sequence and acceptance gates

| Stage | Learn and implement | Acceptance gate |
|---|---|---|
| 1. Local model adapter | Chat/embedding HTTP contracts, timeout, response parsing and errors | Offline mocked contract tests pass |
| 2A. Embeddings | Embedding space, dimensions, Nomic document/query prefixes | Vectors have expected dimensions; prefix and malformed-response tests pass |
| 2B. Cosine similarity | Dot product, magnitude, normalization, cosine geometry and numerical safety | Geometry, invalid-input and corrupt-index tests pass |
| 2C. BM25 | Inverted indexes, term frequency, IDF, document-length normalization, SQLite FTS5 | Lexical retrieval tests pass independently |
| 2D. Reciprocal Rank Fusion | Rank-based fusion of lexical and dense result lists | RRF unit tests pass independently |
| 2E. Retrieval evaluation | Precision@k, Recall@k, MRR, nDCG and hybrid comparison | Metric unit tests pass; labelled sample dataset and reproducible metrics |
| 3. Grounded generation | Context assembly, citation validation, abstention and prompt injection | Grounded answer and failure tests pass |
| 4. PriceAgent knowledge | Product/competitor data ingestion and deterministic calculations | Evidence-backed product/competitor Q&A |
| 5. Evaluation and safety | Retrieval/generation quality, security and operational metrics | Repeatable evaluation and safety test suite |
| 6. Reusable AI service | Provider boundaries, tenant isolation, quotas and observability | Second demo app reuses generic RAG components |

Do not advance to a new implementation stage until its automated test gate passes. BM25 and RRF are not changed as part of the cosine similarity lesson.

## Windows local setup (zero paid inference)

Install Ollama from https://ollama.com/download/windows. From PowerShell:

```powershell
cd apps/price-agent-rag
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt

ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text

$env:APP_ENV = "development"
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_BASE_URL = "http://localhost:11434/v1"
$env:LLM_MODEL = "qwen2.5:1.5b"
$env:LLM_API_KEY = "ollama"
$env:EMBED_MODEL = "nomic-embed-text"
$env:EMBED_DIMENSIONS = "768"

python -m pytest -q tests
uvicorn app:app --reload
```

Run Uvicorn from the directory containing `app.py`. The placeholder bearer value is not a paid API credential. Keep the Ollama endpoint local and do not configure a hosted inference provider.

## Documentation

- [Complete GenAI study guide](GENAI_COMPLETE_STUDY_GUIDE.md) — foundations through production, agents, MCP, fine-tuning and multimodal.
- [Zero-budget RAG/GenAI handbook](ZERO_BUDGET_RAG_GENAI_HANDBOOK.md) — architecture, local setup, safety and milestones.
- [Embedding and vector-dimension lesson](PRICEAGENT_EMBEDDINGS_LESSON.md).
- [Cosine similarity lesson](PRICEAGENT_COSINE_SIMILARITY_LESSON.md).
- [BM25 and SQLite FTS5 lesson](PRICEAGENT_BM25_LESSON.md) — inverted indexes, TF, IDF, document length and practical tests.\n- [Retrieval evaluation lesson](PRICEAGENT_RETRIEVAL_EVALUATION_LESSON.md) — Precision@K, Recall@K, MRR, nDCG and labelled SKU examples.
- [RAG configuration reference](PRICEAGENT_RAG_CONFIGURATION.md) — every variable, defaults and Windows guidance.

## Production boundaries

- Open weights do not automatically mean unrestricted commercial use. Review each model licence.
- Mocked HTTP tests validate our client contract, not the quality or performance of a real model.
- Current dense search is a pure-Python cosine scan; measure scale before introducing an ANN index or another database.
- The current app is a prototype, not a public multi-tenant service. Add authentication, tenant isolation, quotas, safe ingestion, backups and monitoring before public use.
- Retrieved content is untrusted. Prompt instructions do not replace authorization or tool allowlists.
- Price, tax, discount and margin calculations remain deterministic and auditable.
