# GenAI Complete Study Guide — PriceAgent learning curriculum

## How a complete beginner should use this guide

This is a practical course, not a glossary or a list of technologies. You do not need to understand every GenAI term before starting. Follow the lessons in order and do not skip a lesson because its name sounds familiar.

### Who should use it?
- Backend developers who want to build AI-powered applications.
- Students and engineers who understand basic programming and want to learn AI/GenAI practically.
- Product engineers who need to understand when AI is useful and when ordinary code is safer.
- Technical leads and architects who must evaluate cost, quality, security and operational trade-offs.

### What you will be able to do
By completing the course, you should be able to explain the AI/ML/LLM landscape, run a local model, create embeddings, build lexical and semantic retrieval, build a grounded RAG flow, evaluate its quality, use tools safely, and operate a small AI application.

### Before you start
- Basic programming and command-line familiarity.
- Python basics are enough for the PriceAgent exercises; Java experience is useful but not required.
- A Windows, macOS or Linux computer. Local model speed depends on RAM, CPU and GPU. You can complete the retrieval lessons without a GPU or a paid API.
- Git and a code editor.
- For the local model lessons, install Python and Ollama. Do not purchase a subscription or cloud GPU for this course.

### The required lesson sequence

Every lesson must contain these sections, in this order:

1. **What problem does this solve?** Start with a real user/business problem, not a definition.
2. **What is it?** Explain the concept in plain language, then introduce the correct technical terms.
3. **Why do we need it?** Explain what becomes difficult or impossible without it.
4. **Who uses it?** Identify the developer, data engineer, product team or operator who benefits.
5. **When should we use it?** Give suitable and unsuitable situations.
6. **How does it work?** Walk through the internal steps with a small example.
7. **PriceAgent example:** Use a realistic product, SKU, retailer, price or competitor scenario.
8. **Build it:** Inspect the existing repository, make one small change and explain every important line.
9. **Run it:** Provide exact PowerShell commands and show representative expected output.
10. **Test it:** Cover normal cases, boundary cases and failure cases.
11. **Production view:** Explain trade-offs, security, performance, monitoring and operational risks.
12. **Check understanding:** Ask the learner to explain the concept and complete a small exercise. Do not move forward until the learner can explain what was built and why.

### A repeatable study routine

For each lesson, plan approximately 30–60 minutes:
- 10 minutes: understand the business problem and mental model.
- 10–15 minutes: trace the concept with a tiny hand-worked example.
- 15–25 minutes: inspect and run the PriceAgent implementation.
- 5–10 minutes: complete the exercise and explain the result in your own words.

If a lesson is unfamiliar, repeat its small example. Do not copy commands without understanding what each command changes.

### How to know whether you learned it

You should be able to answer these questions without reading the lesson:
- What problem does this concept solve?
- Why is it needed in PriceAgent?
- What happens internally, step by step?
- When would you choose it, and when would you avoid it?
- What can fail in production?
- How do the tests prove the expected behavior?

### Course progress

| Stage | Outcome |
|---|---|
| 0. Understand the application | Explain the existing PriceAgent request and ingestion flows |
| 1. AI and LLM foundations | Know what AI, ML, deep learning and LLMs do |
| 2. Local model usage | Run a local model and understand its request/response lifecycle |
| 3. Embeddings | Convert text into vectors and understand dimensions |
| 4. Cosine similarity | Compare vectors for semantic retrieval |
| 5. BM25 and FTS5 | Find and rank text matches using lexical retrieval |
| 6. Rank fusion | Combine lexical and semantic result lists |
| 7. RAG | Retrieve evidence and generate a grounded answer |
| 8. Evaluation and security | Measure quality and defend the application |
| 9. Agents and tools | Build bounded, permission-controlled tool workflows |
| 10. Production operations | Monitor, scale, version and maintain the application |

---

## Purpose and teaching approach

This is the long-term study map for learning Generative AI from first principles through production engineering. Examples use PriceAgent, Python, FastAPI, Ollama, Nomic Embed Text and SQLite. The project remains zero-budget: local inference, open-source tools and automated tests; no paid APIs, subscriptions, cloud GPU rental or paid hosting.

Each lesson follows the same learning loop:

1. Explain the idea in plain language.
2. Show the mental model and technical internals.
3. Relate it to a PriceAgent use case.
4. Inspect the existing implementation before editing.
5. Implement one small change.
6. Add automated tests before advancing.
7. Run the RAG test suite and record the result.
8. Document commands, expected outputs, trade-offs and production risks.

Do not treat a mocked test as proof that a real model works. Keep offline unit tests and local Ollama smoke tests separate.

## Part A — Foundations

### 1. AI, machine learning, deep learning and Generative AI
- Artificial intelligence versus machine learning.
- Supervised, unsupervised, self-supervised and reinforcement learning.
- Deep neural networks and representation learning.
- Discriminative models versus generative models.
- Where LLMs, embedding models, classifiers and recommendation models fit.
- PriceAgent example: deterministic price calculations versus generated natural-language explanations.

### 2. Language-model fundamentals
- What a language model predicts.
- Tokens, tokenization and vocabulary.
- Token IDs and token embeddings.
- Context window, prompt length and output tokens.
- Pretraining, next-token prediction and data distributions.
- Why fluent text can still be factually wrong.
- Temperature, top-k, top-p, repetition penalties and deterministic settings.

### 3. Neural-network and transformer foundations
- Parameters, weights, layers, activations and loss.
- Forward pass, backpropagation and gradient descent (conceptual level).
- Sequence modelling and attention.
- Self-attention: queries, keys and values.
- Multi-head attention, positional information and feed-forward blocks.
- Transformer encoder, decoder and encoder-decoder patterns.
- Why transformer models parallelize training but inference still has sequential token generation.
- KV cache and its memory/performance implications.

### 4. LLM families and model lifecycle
- Base model versus instruction-tuned/chat model.
- Pretraining, supervised fine-tuning and preference alignment.
- Open weights versus open source; model code, weights, data and licence are different things.
- Model cards, acceptable-use policies and commercial licence checks.
- Quantization (for example 4-bit/8-bit), quality/memory/latency trade-offs.
- CPU inference, GPU inference, VRAM and RAM.
- Ollama model tags, quantized variants, context length and model storage.
- How to select small models for a 16 GB Windows computer.

## Part B — Prompting and model interaction

### 5. Prompt engineering
- System, developer and user message roles.
- Instruction hierarchy and message boundaries.
- Clear task, context, constraints and output schema.
- Few-shot examples and when they help.
- Delimiters and untrusted input boundaries.
- Structured output and JSON schema validation.
- Prompt templates, versioning and regression tests.
- Prompt injection versus ordinary user instructions.
- Why prompts alone are not security controls.

### 6. Inference and generation controls
- Chat-completion request/response lifecycle.
- Streaming versus non-streaming responses.
- Stop sequences, max output tokens and context budgeting.
- Temperature and sampling trade-offs.
- Timeouts, retries, cancellation and concurrency limits.
- Model loading, warm-up and cold-start latency.
- Local OpenAI-compatible APIs and Ollama's native API.
- Provider adapters and model abstraction boundaries.

## Part C — Embeddings and information retrieval

### 7. Embeddings
- What an embedding is and what it is not.
- Semantic space, dimensions and vector shape.
- Document and query task prefixes in Nomic.
- Matryoshka dimensions and storage/quality trade-offs.
- Embedding normalization and model compatibility.
- Model/version metadata and re-embedding migrations.
- Batch embedding, throughput and memory.
- Embedding privacy and retention.

### 8. Vector mathematics
- Scalars, vectors, coordinates and vector spaces.
- Dot product and geometric interpretation.
- Euclidean norm / vector magnitude.
- Unit vectors and normalization.
- Cosine similarity and its [-1, 1] range.
- Zero vectors, invalid values, dimension mismatch and numerical stability.
- Euclidean distance and dot-product similarity.
- Why similarity scores are not probabilities.
- Tests with hand-computed vectors and semantic examples.

### 9. Document preparation and chunking
- Source parsing and normalization.
- Sentence, paragraph, fixed-size and recursive chunking.
- Chunk size and overlap.
- Metadata, document IDs, source URLs and provenance.
- Tables, product catalogues, reviews and long reports.
- Duplicate detection, incremental ingestion and deletion.
- Context-window budget and chunk selection.
- Evaluation-driven chunk tuning.

### 10. Lexical and vector retrieval
- Inverted indexes and full-text search.
- Term frequency, inverse document frequency and BM25.
- SQLite FTS5 ranking and query sanitization.
- Dense retrieval with cosine similarity.
- Top-k, filters, thresholds and metadata constraints.
- Hybrid retrieval and Reciprocal Rank Fusion.
- Candidate generation versus reranking.
- Cross-encoder rerankers and their inference cost.
- Approximate nearest-neighbor search (HNSW, IVF) and when to move beyond brute-force.
- Retrieval evaluation: Precision@k, Recall@k, MRR and nDCG.

### 11. RAG architecture
- Why RAG exists and when it is preferable to fine-tuning.
- Offline ingestion versus online query flow.
- Indexing, retrieval, context assembly and generation.
- Query rewriting, multi-query retrieval and decomposition.
- Parent-child retrieval and metadata-aware search.
- Context compression and reranking.
- Citation mapping and source provenance.
- No-result behavior and abstention.
- RAG failure modes: poor parsing, bad chunks, wrong embedding model, retrieval miss, context overload and generation hallucination.

## Part D — Grounded generation and quality

### 12. Grounded answering and citations
- Evidence selection and context formatting.
- System prompts that constrain answer scope.
- Citation IDs and source validation.
- Faithfulness, relevance and completeness.
- Abstention when evidence is missing.
- Conflicting, stale and duplicate sources.
- Why an LLM citation is not trustworthy until validated by application code.
- PriceAgent examples: product specification Q&A and competitor observations.

### 13. Hallucinations and reliability
- Factual hallucination, fabricated citations and unsupported inference.
- Retrieval failure versus generation failure.
- Confidence calibration and why model self-confidence is insufficient.
- Deterministic calculations for prices, percentage deltas, margins and taxes.
- Evidence freshness and timestamp awareness.
- Output validation, schema validation and safe fallbacks.
- Human review for high-impact decisions.

### 14. Evaluation and testing
- Unit, integration, contract, regression and end-to-end tests.
- Offline deterministic fixtures versus live model smoke tests.
- Golden datasets and labelled relevant passages.
- Retrieval metrics: Recall@k, Precision@k, MRR and nDCG.
- Generation metrics: correctness, faithfulness, relevance and citation precision.
- LLM-as-judge limitations and human evaluation.
- Adversarial tests, prompt-injection tests and regression suites.
- Latency, throughput, token usage and memory measurements.
- Dataset versioning and reproducible experiments.

## Part E — Advanced GenAI application patterns

### 15. Structured generation
- JSON mode versus schema-constrained output.
- Pydantic validation and retry/repair boundaries.
- Function calling and tool schemas.
- Idempotency and validation before side effects.
- Never trust generated SQL, URLs, shell commands or monetary values without policy checks.

### 16. Tool use and AI agents
- Difference between a chatbot, workflow and agent.
- Tool selection and tool execution loops.
- Planner/executor patterns and bounded iteration.
- Tool permissions, allowlists and argument validation.
- Human approval for destructive or external actions.
- State, memory, checkpoints and recovery.
- Agent evaluation, tracing and failure containment.
- Why deterministic workflows should be preferred when a fixed process is sufficient.

### 17. MCP and integration protocols
- What Model Context Protocol is designed to standardize.
- Hosts, clients, servers, tools, resources and prompts.
- Tool discovery and invocation.
- Authentication, authorization and trust boundaries.
- Prompt injection through tool results.
- MCP versus REST APIs and function calling.
- Securely exposing PriceAgent read-only product and report tools.

### 18. Memory and conversational systems
- Conversation history versus durable memory.
- Short-term state and long-term knowledge.
- Summarization and context-window management.
- Retrieval of conversation memories.
- User consent, deletion and retention.
- Memory poisoning and cross-user isolation.
- Why user memory should not become an uncontrolled source of business truth.

### 19. Fine-tuning and adaptation
- Prompting versus RAG versus fine-tuning.
- Supervised fine-tuning, LoRA and QLoRA concepts.
- Training data quality and licensing.
- When fine-tuning helps style, format or task behavior.
- Why fine-tuning is not a reliable way to keep changing competitor prices current.
- Evaluation and rollback of adapted models.
- Hardware constraints for a zero-budget Windows learning environment.

### 20. Multimodal GenAI
- Text, image, audio and video models.
- Vision-language models and OCR.
- Speech-to-text and text-to-speech.
- Multimodal embeddings and cross-modal retrieval.
- Product image understanding and catalogue enrichment.
- Privacy, storage and evaluation requirements.
- Local hardware and model-size limitations.

## Part F — Production engineering

### 21. Security and responsible AI
- Prompt injection and indirect prompt injection.
- Untrusted retrieved content and tool output.
- SSRF and unsafe document ingestion.
- Data leakage and tenant isolation.
- PII and secret redaction.
- Authorization outside the LLM.
- Output encoding and safe rendering.
- Model licence, provenance and acceptable-use policies.
- Abuse prevention, rate limits and audit trails.

### 22. Performance and scalability
- Model size, quantization and context length.
- CPU versus GPU inference.
- Batching and concurrency.
- KV cache and memory pressure.
- Streaming and time-to-first-token.
- Embedding batch throughput.
- Brute-force vector search versus ANN indexes.
- Caching embeddings and query results.
- Backpressure, timeouts and graceful degradation.
- Capacity testing before selecting infrastructure.

### 23. Observability and operations
- Trace ingestion, retrieval, prompt assembly and generation separately.
- Log model name/version, latency and failure class without logging secrets or sensitive prompts.
- Track retrieval scores, result IDs and citation validity.
- Metrics for p50/p95 latency, errors, throughput and resource use.
- Model and prompt versioning.
- Data/index backups and restore drills.
- Re-indexing and model migration procedures.
- Incident response and rollback.

### 24. Deployment and architecture
- Local development versus hosted inference.
- FastAPI service boundaries.
- Worker queues for asynchronous ingestion.
- SQLite limitations and migration criteria.
- PostgreSQL/pgvector when justified by measured needs.
- Containerization and deployment only when needed.
- Authentication, tenant isolation and quotas before public multi-tenant launch.
- Cost modelling even for open-weight/self-hosted systems: hardware, storage, power and operations are not free.

## Part G — PriceAgent capstone

### 25. Evidence-backed competitor intelligence
- Ingest product catalogues, permitted public pages, reviews and price observations.
- Normalize product identity, retailer, currency and timestamps.
- Use exact deterministic SQL/Python calculations for prices and percentage changes.
- Retrieve supporting evidence using hybrid search.
- Generate a concise explanation with citations and data freshness.
- Detect missing, conflicting and stale observations.
- Never ask the LLM to invent a competitor's price, margin or reason for a price change.

### 26. Reusable RAG platform
- Separate generic ingestion, chunking, embeddings, retrieval, generation and evaluation from PriceAgent business rules.
- Provider interfaces for local model adapters.
- Configuration and model metadata.
- Versioned prompts and schemas.
- Automated test suite and sample dataset.
- Reusable documentation and local setup scripts.
- A second demo application to prove reuse.

## Recommended learning order

Complete the current retrieval foundations before building agents:

1. Embeddings and vector dimensions.
2. Cosine similarity.
3. BM25 and SQLite FTS5.
4. Reciprocal Rank Fusion.
5. Chunking and metadata quality.
6. End-to-end RAG retrieval evaluation.
7. Grounded generation and citations.
8. Prompt injection and security.
9. Structured output and tool calling.
10. Agent workflows and MCP.
11. Evaluation, observability and production operations.
12. Fine-tuning and multimodal systems.

## Definition of done for every lesson

A lesson is complete only when:
- The concept is explained in plain language and technically accurately.
- The relevant existing PriceAgent files have been inspected.
- The smallest implementation change is committed on a feature branch.
- Automated tests cover normal and failure cases.
- The RAG test suite passes, or failures are explicitly diagnosed.
- Real Ollama smoke tests are distinguished from mocked tests.
- Windows PowerShell commands and expected outputs are documented.
- Configuration, security, performance and trade-offs are explained.
- The next lesson is not started before the current acceptance gate passes.


## Current practical lesson — Retrieval evaluation

Continue with [PriceAgent Retrieval Evaluation](PRICEAGENT_RETRIEVAL_EVALUATION_LESSON.md). This lesson teaches how to measure whether search finds the correct product evidence, using independently labelled SKU examples.

Complete the metrics in this order:
1. Precision@K — relevance among the first K results.
2. Recall@K — coverage of all known relevant evidence.
3. MRR — rank of the first relevant result.
4. nDCG@K — quality of the ordering.
5. Compare BM25, cosine and hybrid RRF on the same labelled query set.

Do not treat retrieval metrics as answer-quality metrics. They measure retrieval only; faithfulness and citation correctness require a separate generation evaluation.

**Current implementation:** `ragapp/evaluation.py` provides deterministic offline metrics. Tests are in `tests/test_evaluation.py`. The first sample uses Samsung AX100 product evidence. Expand it into a versioned golden dataset before making production retrieval decisions.
