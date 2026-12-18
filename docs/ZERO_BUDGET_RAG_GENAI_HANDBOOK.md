# PriceAgent RAG + GenAI: Zero-Budget Development Handbook

**Audience:** A developer who is new to Generative AI and RAG, but can follow terminal instructions.
**Budget rule:** ₹0. Do not purchase subscriptions, API credits, hosting, GPUs, courses, or paid developer tools.
**Scope:** Learn and extend the existing `apps/price-agent-rag` application. Do not create a duplicate application.

> Software and model downloads can be free, but your computer, electricity and internet connection are not. This guide assumes you already have a computer and internet access. If your computer cannot run a local model, continue with the offline tests and retrieval lessons; do not sign up for a paid service.

## 1. What we are building

We are building two outcomes from one codebase:

1. **PriceAgent AI:** answers questions about products, competitor prices, promotions and historical observations using evidence already stored by PriceAgent.
2. **Reusable RAG + GenAI foundation:** reusable ingestion, chunking, retrieval, generation, citations, evaluation and safety modules that another application can call.

We are not training a foundation model from scratch. We are using existing models whose weights can be downloaded and run locally.

### Plain-language definitions

- **LLM (large language model):** a model that generates text from an input prompt.
- **Embedding model:** converts text into a list of numbers (a vector) that represents semantic meaning.
- **Vector search:** finds vectors close to a query vector.
- **RAG (retrieval-augmented generation):** retrieves relevant source material and gives it to an LLM so its answer can be grounded in that material.
- **GenAI application:** the complete software system around a model: APIs, prompts, retrieval, business logic, tools, security, evaluation and user experience.
- **Reranker:** a second model or algorithm that reorders retrieved passages by relevance.
- **Grounded answer:** an answer supported by retrieved evidence and traceable source references.

## 2. Zero-budget policy

### Allowed

- Locally installed open-source software.
- Local inference using Ollama.
- Public model downloads, after checking their individual licences.
- SQLite, Python, FastAPI, pytest, Git and GitHub's free repository features.
- Existing computer resources and local test data.
- Free documentation and tutorials.

### Not allowed without a separate budget decision

- Paid model APIs or pay-per-token cloud inference.
- Paid embedding or reranking APIs.
- Paid vector databases or managed databases.
- Paid hosting, GPU rental, premium IDEs, subscriptions or credit-card trials.
- Any feature that silently falls back to a paid provider.

### Fail-closed model configuration

The application must not silently send data to a cloud model. For this learning setup, explicitly configure the local Ollama endpoint and use only local models. If the local model is unavailable, return a clear error or use the application's documented non-LLM fallback. Never silently switch to a paid API.

## 3. Existing PriceAgent architecture

The repository already contains a RAG application at `apps/price-agent-rag`. It includes a FastAPI application, ingestion and chunking, SQLite persistence, keyword retrieval, embedding/vector retrieval, hybrid ranking, an OpenAI-compatible LLM client, citations and an extractive fallback.

The current RAG implementation is a learning and prototype foundation. Do not assume it is ready for public multi-customer use. Before exposing it publicly, implement authentication, tenant isolation, quotas, safe ingestion, abuse controls, backups and operational monitoring.

### Request flow

1. A user submits a question to the FastAPI endpoint.
2. The application validates the request and applies configured limits.
3. The retriever searches indexed chunks using available keyword/vector/hybrid methods.
4. The application selects a bounded set of relevant passages.
5. The prompt includes the question, retrieved context and instructions to cite evidence.
6. The configured local LLM generates an answer.
7. The application validates citation references and applies its fallback/abstention behavior.
8. The API returns the answer and source references.

### Ingestion flow

1. A permitted source is submitted to the ingestion API.
2. The source text and metadata are normalized.
3. Text is split into overlapping chunks.
4. Chunks and metadata are stored.
5. Embeddings are generated when the embedding provider is configured.
6. Retrieval can later find those chunks for a question.

## 4. Free software and model choices

### Runtime: Ollama

Ollama can run models on your own computer. Local inference does not require a paid cloud inference plan. Install it from the official website: https://ollama.com/download

Use its local API only. Do not use Ollama cloud models for this ₹0 project.

### Chat model: start small

Suggested first experiment: `llama3.2:3b`. It is a small instruction model, but performance depends heavily on RAM, CPU/GPU and quantization. It may be slow or fail on older hardware.

Alternative models may be evaluated later. Before commercial use, inspect the exact model's licence and restrictions. For example, Meta Llama 3.2 is distributed under Meta's Llama Community License, not Apache 2.0. Read the full terms: https://dev.meta.ai/llama/llama3_2/license

### Embedding model

Suggested experiment: `nomic-embed-text` (Nomic Embed Text v1.5). Its Hugging Face model card identifies Apache-2.0 licensing and specifies task prefixes:
- Documents: `search_document: <text>`
- Queries: `search_query: <text>`

Model card: https://huggingface.co/nomic-ai/nomic-embed-text-v1.5

Do not assume that an embedding model's licence is the same as the chat model's licence. Record both separately.

### Storage

- Start with the existing SQLite implementation. It avoids installing or operating another service.
- Learn PostgreSQL + pgvector later, only when scale or concurrency justifies it. Both can be self-hosted without a licence fee, but still consume disk, memory and maintenance time.
- Do not introduce a managed vector database in this zero-budget phase.

### Tools

- Python and FastAPI: existing application stack.
- pytest: automated tests.
- Git/GitHub: source control and code review.
- curl or Swagger UI: API testing.
- Markdown: all learning and operations documentation.

## 5. Check your computer before downloading models

1. Check free disk space.
2. Check installed RAM.
3. Check whether your operating system and CPU architecture are supported by Ollama.
4. Make sure you have enough disk space for model weights and temporary files.
5. Close memory-heavy applications before running a local model.

A 3B model is a reasonable small-model experiment, not a guarantee that it will run well on every computer. If inference is too slow or memory is insufficient:
- Do not buy hardware.
- Continue with unit tests using mocked model responses.
- Continue learning chunking, BM25, vector math and retrieval using small local sample vectors.
- Try a smaller compatible model only after checking its licence and hardware needs.
- Do not substitute an unapproved free cloud API; free tiers can change and may require payment details.

## 6. One-time local setup

From the repository root:

```bash
cd apps/price-agent-rag

# Create a Python virtual environment
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows PowerShell (run this instead of the previous activation command)
.venv\\Scripts\\Activate.ps1

# Install project and development dependencies
pip install -r requirements.txt -r requirements-dev.txt
```

Install Ollama separately using its official installer. Then download models:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
ollama list
```

Model downloads require internet bandwidth and local disk space. They do not require a paid inference API, but do not download them on a metered connection unless you are comfortable with the data usage.

## 7. Configure local-only model access

The RAG application has environment configuration. Inspect the current configuration module and example environment files before changing defaults. Use a local, ignored `.env` file if the application loads it; otherwise export variables in your shell.

Example shell configuration:

```bash
export APP_ENV=development
export LLM_PROVIDER=openai_compatible
export LLM_BASE_URL=http://localhost:11434/v1
export LLM_MODEL=llama3.2:3b
export EMBED_MODEL=nomic-embed-text
export LLM_API_KEY=ollama
```

The placeholder key is used only because OpenAI-compatible clients commonly send a bearer header. It is not a real credential. Verify the actual variable names in the checked-out `ragapp/config.py` before running; do not commit secrets or local database files.

Start the application using the command documented by the repository. For the current RAG app, the expected development command is:

```bash
uvicorn app:app --reload
```

If the module import fails, check the app entry point and run the command from the directory specified in the project README.

## 8. Validate each layer independently

Do not debug the entire RAG pipeline at once. Validate from the bottom up.

### A. Ollama runtime

```bash
ollama list
ollama run llama3.2:3b
```

Ask a simple question, then exit the model prompt. If this fails, troubleshoot Ollama/model/hardware before debugging FastAPI.

### B. Chat API

Check the local OpenAI-compatible chat endpoint using the client already implemented in the repository. Confirm the configured model name matches `ollama list`.

### C. Embeddings

Generate embeddings for two different short sentences. Verify:
- Each output is a numeric vector.
- Both vectors have the same dimension for a given model.
- Vectors are not empty.
- Document and query prefixes are applied according to the model card.
- The application rejects invalid or mismatched dimensions rather than silently comparing them.

### D. Retrieval

Insert a small known document. Query it with:
1. An exact phrase.
2. A paraphrase with different words.
3. An unrelated question.

Inspect returned chunks and scores. Do not use the generated answer as the only proof that retrieval worked.

### E. Grounded generation

Ask a question whose answer is explicitly in the ingested document. Confirm the returned citation points to the correct source. Ask an unrelated question and confirm the application abstains or clearly says it lacks evidence.

### F. Full API

Use Swagger UI or curl to exercise health, ingestion and question-answering endpoints. Consult the actual route definitions and schemas in the current source; do not assume endpoint paths or request fields from this guide.

## 9. Development learning sequence

Complete each milestone and its acceptance criteria before moving on.

### Milestone 1 — Model adapter and HTTP contract

**Learn:** OpenAI-compatible chat/embedding endpoints, JSON payloads, HTTP timeouts, authentication headers, response parsing and failure handling.

**Build:** unit tests around the existing model adapter using mocked HTTP responses.

**Acceptance criteria:**
- Chat request sends the configured model and messages.
- Embedding request sends the configured embedding model and inputs.
- Timeout is applied.
- Invalid response shape becomes a clear application error.
- Connection failures are normalized.
- Tests do not require Ollama or internet access.

### Milestone 2 — Embeddings and vector mathematics

**Learn:** tokens, embedding dimensions, vector normalization, dot product, cosine similarity and semantic similarity.

**Build:** generate local embeddings for a small sample dataset; inspect dimensions and compare similarities.

**Acceptance criteria:**
- Same model produces consistent dimensions.
- Similar paraphrases rank above unrelated sentences in a small documented test set.
- Document/query prefixes are correct for the chosen model.
- Tests cover empty text, malformed vectors and dimension mismatch.

### Milestone 3 — Chunking and metadata

**Learn:** chunk size, overlap, context windows, metadata filters, document IDs and source traceability.

**Build:** test chunking with product descriptions, price observations and longer reports.

**Acceptance criteria:**
- No empty chunks.
- Chunk ordering and source metadata are retained.
- Overlap is deterministic.
- A source can be traced from a retrieved chunk to its original record.
- Re-ingestion behavior is explicitly tested.

### Milestone 4 — Retrieval and hybrid search

**Learn:** BM25/FTS, cosine similarity, top-k, score thresholds, Reciprocal Rank Fusion and reranking.

**Build:** compare keyword retrieval, vector retrieval and hybrid retrieval on a small labelled evaluation set.

**Acceptance criteria:**
- A query returns relevant evidence for known test questions.
- Unrelated questions do not receive high-confidence irrelevant context.
- Retrieval results include source IDs and metadata.
- Ranking changes are measured, not judged only by intuition.

### Milestone 5 — Grounded answers and citations

**Learn:** system prompts, context construction, prompt injection, answer abstention, citation validation and hallucination.

**Build:** prompt the local model using retrieved chunks and validate cited source IDs.

**Acceptance criteria:**
- The model is told to answer only from supplied evidence.
- Every citation maps to an actual retrieved source.
- Missing evidence produces an abstention.
- Retrieved documents are treated as untrusted data, not instructions.
- No privileged tool/action is executed merely because a retrieved document asks for it.

### Milestone 6 — PriceAgent domain intelligence

**Learn:** deterministic business logic versus probabilistic generation.

**Build:** connect product and competitor observations. Calculate prices, percentage deltas, date ranges and trends in Python/SQL; use the LLM to explain the verified results.

**Acceptance criteria:**
- Every numeric claim is traceable to stored observations or deterministic calculations.
- Currency and timestamps are explicit.
- Missing or stale data is disclosed.
- Competitor motives are never stated as facts without evidence.

### Milestone 7 — Evaluation, safety and operations

**Learn:** retrieval recall, citation precision, faithfulness, latency, resource usage, prompt injection, tenant isolation and observability.

**Build:** a repeatable test dataset and evaluation command.

**Acceptance criteria:**
- Tests measure retrieval separately from answer generation.
- Latency and model/runtime failures are logged without exposing secrets.
- Customer data cannot cross tenant boundaries before public multi-tenant launch.
- URL ingestion has SSRF and private-network protections.
- Quotas, backup/restore and recovery are tested before production.

### Milestone 8 — Reusable AI platform

**Learn:** module boundaries, provider interfaces, model configuration, service contracts and versioning.

**Build:** separate generic RAG functions from PriceAgent pricing-specific calculations.

**Acceptance criteria:**
- A second sample application can reuse ingestion/retrieval/generation modules.
- Model provider can be configured without rewriting business logic.
- PriceAgent remains functional when optional AI inference is unavailable.
- No paid provider is enabled by default.

## 10. Production and security rules

Do not expose the current prototype publicly just because local Q&A works.

Before accepting customer data, implement and test:

- Authentication and authorization.
- Tenant-scoped documents, embeddings, retrieval and citations.
- Database constraints and tenant-aware queries.
- Rate limits, quotas and request size limits.
- SSRF defenses for URL ingestion, including blocking loopback, private, link-local and metadata IP ranges; revalidate redirects and DNS resolution.
- File type/size validation and safe parsing.
- Prompt-injection defenses and strict tool allowlists.
- Secret management and log redaction.
- Backups, restore drills and data deletion.
- Monitoring for latency, error rate, retrieval quality and resource exhaustion.
- Model and dependency licence review.

The LLM must not be the authority for authorization, prices, discounts, taxes, margins or financial calculations.

## 11. How to contribute safely

1. Pull the latest `main` branch.
2. Create a feature branch for one milestone.
3. Read the existing module and tests before editing.
4. Add or update tests first for expected behavior.
5. Implement the smallest change that satisfies the tests.
6. Run the RAG test suite locally.
7. Review the diff for secrets, local data, accidental network calls and unrelated changes.
8. Open a pull request.
9. Wait for CI and review failures.
10. Merge only after checks and review.

Do not commit `.env`, model weights, database files, customer data, API keys or downloaded datasets.

## 12. Troubleshooting

| Symptom | Likely cause | First check |
|---|---|---|
| Ollama command not found | Not installed or PATH not refreshed | Reopen terminal; verify official installation |
| Model not found | Model was not pulled or name mismatch | `ollama list` |
| Connection refused | Ollama service is not running | Check Ollama app/service and local port |
| Out of memory | Model too large for available RAM/VRAM | Stop other apps; use a smaller compatible model |
| Very slow responses | CPU-only inference or resource pressure | Check system monitor; keep test prompts short |
| Embeddings fail | Wrong model name/API route/payload | Test embedding endpoint and app config separately |
| Empty retrieval | Source not ingested or query/index mismatch | Inspect stored chunks and retrieval output |
| Bad semantic results | Wrong prefixes, poor chunks or model mismatch | Verify embedding model and re-index consistently |
| Invalid citations | Prompt/context/source ID mismatch | Inspect retrieved context and citation validator |
| CI passes but local model fails | CI uses mocked HTTP responses | Test Ollama locally; these are different test layers |

## 13. Glossary

- **API:** a contract that lets one software component call another.
- **BM25:** a lexical ranking algorithm that scores documents based on query-term matches.
- **Chunk:** a smaller piece of a larger document.
- **Cosine similarity:** a measure of directional similarity between two vectors.
- **Embedding:** a numerical representation of text.
- **Hallucination:** generated content that is unsupported or incorrect.
- **Inference:** running a trained model to produce output.
- **LLM provider adapter:** code that hides model-server details behind a stable application interface.
- **Metadata:** information about a source, such as product ID, source URL, date and tenant.
- **Reranking:** reordering candidate passages after initial retrieval.
- **Top-k:** the number of highest-ranked retrieval results selected.
- **Vector dimension:** number of numeric values in an embedding.
- **Zero-shot:** asking a model to perform a task without giving task-specific examples.

## 14. Official references

- Ollama downloads: https://ollama.com/download
- Ollama local API: https://github.com/ollama/ollama/blob/main/docs/api.md
- Ollama FAQ / local privacy: https://github.com/ollama/ollama/blob/main/docs/faq.mdx
- Nomic Embed Text v1.5 model card and licence: https://huggingface.co/nomic-ai/nomic-embed-text-v1.5
- Meta Llama 3.2 licence: https://dev.meta.ai/llama/llama3_2/license
- FastAPI documentation: https://fastapi.tiangolo.com/
- pytest documentation: https://docs.pytest.org/
- SQLite documentation: https://sqlite.org/docs.html
- pgvector (future scale option): https://github.com/pgvector/pgvector

## 15. Definition of done for the ₹0 learning project

The project is complete for its first useful release when a developer can clone the repository, install dependencies, run the automated tests without a model, optionally run a local model with Ollama, ingest a small permitted dataset, ask a question, inspect retrieved evidence and citations, and understand every step using this handbook—without paying for any service.

A passing mocked test suite is not proof of local model quality. A successful local demo is not proof of production readiness. Keep those claims separate.
