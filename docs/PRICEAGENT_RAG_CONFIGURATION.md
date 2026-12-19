# PriceAgent RAG — Configuration reference

This reference documents every environment variable read by `apps/price-agent-rag/ragapp/config.py`. Values shown are defaults from the application configuration; use PowerShell environment variables for a temporary local session or an ignored local .env file if applicable.

| Variable | Default | Purpose | Guidance |
|---|---|---|---|
| `APP_ENV` | `development` | Selects the environment-specific file `env/.env.<APP_ENV>` | Use development locally; do not put secrets in tracked environment files. |
| `DATABASE_PATH` | `data/rag.db` | SQLite database location | Keep database files out of Git; back up and protect them. |
| `ADMIN_KEY` | empty | Protects administrative ingestion/deletion routes | Set a long random local secret before using admin endpoints. Never commit it. |
| `LLM_PROVIDER` | `none` | Enables/disables the compatible LLM adapter | Set `openai_compatible` for local Ollama; default disables model calls. |
| `LLM_BASE_URL` | `http://localhost:11434/v1` | OpenAI-compatible API base URL | For this zero-cost setup keep it local; do not point it at a paid hosted provider. |
| `LLM_MODEL` | `llama3.2:3b` | Chat model identifier sent to the provider | Must match a model installed in Ollama. Model licence and memory use must be checked. |
| `LLM_API_KEY` | empty | Optional bearer token sent to the compatible endpoint | Local Ollama generally does not require a real secret; use a placeholder only if required by a client. Never use a paid API key for this project. |
| `EMBED_MODEL` | empty | Embedding model identifier | Set `nomic-embed-text` for local Nomic embeddings. |
| `EMBED_DIMENSIONS` | `768` | Expected embedding vector length | Must match the model's actual output and all vectors in the index. Re-embed after changing dimensions/model. |
| `LLM_TIMEOUT` | `120` seconds | HTTP timeout for model requests | Increase only for measured slow local inference; avoid unbounded requests. |
| `ASK_RATE_LIMIT` | `30` | Per-process request rate limit used by the API | Prototype protection only; a production deployment needs a shared distributed limiter. |
| `TOP_K` | `5` | Default number of retrieved chunks | Tune with an evaluation dataset; larger context is not always better. |
| `CHUNK_WORDS` | `120` | Target words per chunk | Tune by document type and retrieval evaluation. |
| `CHUNK_OVERLAP` | `20` | Overlapping words between adjacent chunks | Must be smaller than chunk size; overlap increases storage and duplicate evidence. |
| `MAX_FETCH_BYTES` | `1000000` | Maximum bytes read by URL ingestion | Keep bounded; also enforce URL/SSRF, content-type and parser safeguards. |

## Windows PowerShell: local Ollama session

Run from `apps/price-agent-rag`:

```powershell
$env:APP_ENV = "development"
$env:LLM_PROVIDER = "openai_compatible"
$env:LLM_BASE_URL = "http://localhost:11434/v1"
$env:LLM_MODEL = "qwen2.5:1.5b"
$env:LLM_API_KEY = "ollama"
$env:EMBED_MODEL = "nomic-embed-text"
$env:EMBED_DIMENSIONS = "768"
$env:LLM_TIMEOUT = "120"
$env:TOP_K = "5"
```

For an administrative API key, generate one locally rather than copying a sample secret:

```powershell
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($bytes)
$rng.Dispose()
$env:ADMIN_KEY = [Convert]::ToBase64String($bytes)
```

The values set with `$env:` apply only to the current PowerShell process and child processes. They are not persistent Windows environment settings.

## Start and test

```powershell
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q tests
uvicorn app:app --reload
```

Run the server command from the directory containing `app.py`. Swagger UI is normally available at `http://127.0.0.1:8000/docs` while the development server is running.

## Security and operating notes

- Do not commit .env files, database files, model weights, user data, credentials or local logs.
- Keep Ollama bound to the local machine for this single-computer learning setup.
- The current app's rate limit is process-local and is not sufficient for multi-worker or public production use.
- Protect the SQLite database and source documents; embeddings are derived from source content and are not automatically anonymous.
- Review the chat model's exact licence before redistribution or commercial use.
- Configuration changes to embedding model, dimension or preprocessing require a controlled re-index/re-embedding process.
