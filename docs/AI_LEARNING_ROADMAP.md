# PriceAgent AI learning and implementation roadmap

This guide extends the existing `apps/price-agent-rag` application. It is not a second RAG implementation.

## Target architecture

- **RAG application:** ingest trusted product specifications, reviews, permitted competitor observations and internal reports; chunk and index them; retrieve relevant evidence; cite the source documents.
- **GenAI runtime:** use an open-weight instruction model through an OpenAI-compatible API. Ollama is the local learning runtime; vLLM is a later serving option when throughput and GPU capacity justify it.
- **Embeddings:** use a separate embedding model to represent chunks and questions as vectors. The current application supports keyword-only retrieval or hybrid BM25 + cosine similarity retrieval.
- **Business intelligence:** calculate price deltas, percentage changes, moving averages and margin impact in deterministic Python/SQL. Ask the LLM to explain verified calculations, not invent arithmetic.
- **Reusable platform:** keep ingestion, chunking, retrieval, generation, citation validation and evaluation behind clear module boundaries so another application can reuse them.

## Learning sequence

| Milestone | Learn | Deliverable |
|---|---|---|
| 1. Local model adapter | OpenAI-compatible chat and embedding APIs; request/response contracts; timeouts and failures | Offline contract tests for the existing Ollama-compatible client |
| 2. Embeddings and retrieval | Tokenization, vector dimensions, cosine similarity, BM25, reciprocal-rank fusion | Run a local embedding model and compare keyword vs hybrid retrieval |
| 3. Grounded generation | Context construction, prompt injection boundaries, citations, abstention | Answers with source references and safe fallback |
| 4. PriceAgent knowledge | Ingest product/competitor observations and reports | Evidence-backed competitor Q&A |
| 5. Evaluation | Retrieval recall, citation precision, answer faithfulness, latency and cost | Repeatable offline evaluation dataset |
| 6. Reusable AI service | API boundaries, tenant isolation, quotas, model routing and observability | Shared RAG/GenAI service used by PriceAgent and a second demo app |

## Local setup (no paid model API)

From the repository root:

```bash
cd apps/price-agent-rag
python -m venv .venv
# Activate the virtual environment for your operating system.
pip install -r requirements.txt -r requirements-dev.txt
```

Install Ollama separately, then pull two models:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Set local environment variables before starting the app:

```bash
export APP_ENV=development
export LLM_PROVIDER=openai_compatible
export LLM_BASE_URL=http://localhost:11434/v1
export LLM_MODEL=llama3.2:3b
export EMBED_MODEL=nomic-embed-text
export LLM_API_KEY=ollama
export ADMIN_KEY=replace-with-a-local-random-secret
uvicorn app:app --reload
```

Ollama commonly accepts a placeholder API key for its OpenAI-compatible local endpoint. The local key is not a production secret. Keep `.env` out of version control.

## First milestone: model adapter contract

Run:

```bash
python -m pytest -q tests
```

The adapter tests use a fake HTTP response. They verify the request URL, model name, messages/input, temperature, bearer header, timeout, response parsing and normalized transport errors. They do not require Ollama to be installed or running.

After the offline tests pass, verify the real local runtime manually:

1. Start Ollama and confirm the models are present with `ollama list`.
2. Start the FastAPI app.
3. Call `GET /api/health`; expect `llm=true` and `embeddings=true` when configured.
4. Ingest a source using the admin-protected endpoint.
5. Ask a question whose answer is present in that source; verify that the answer includes valid citations.
6. Ask an unrelated question; verify the system abstains rather than calling the model without retrieved evidence.

## Important boundaries

- "Open-weight" does not automatically mean unrestricted commercial use. Review the selected model's licence and acceptable-use terms before commercial deployment.
- The first milestone tests the adapter contract, not the quality or speed of the local model.
- Current vector search is a pure-Python cosine scan and is suitable only for a small knowledge base. Move to pgvector or another vector index when measured scale requires it.
- The current RAG app uses SQLite and has no user/tenant authentication. Do not expose its admin ingestion API or customer-specific knowledge bases publicly until tenant isolation and authorization are implemented.
- Retrieved web content is untrusted input. Prompt instructions help but do not eliminate prompt injection; keep tools and privileged actions outside the model's authority.
- Price and margin calculations must remain deterministic and auditable.
