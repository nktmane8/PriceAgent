"""Tiny client for any OpenAI-compatible server (Ollama, LM Studio, vLLM)."""
import json
import math
import urllib.request

from . import config


class LLMError(Exception):
    pass


def enabled() -> bool:
    return config.LLM_PROVIDER == "openai_compatible"


def embeddings_enabled() -> bool:
    return enabled() and bool(config.EMBED_MODEL)


def _post(path: str, payload: dict) -> dict:
    req = urllib.request.Request(config.LLM_BASE_URL + path, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          **({"Authorization": "Bearer " + config.LLM_API_KEY} if config.LLM_API_KEY else {})})
    try:
        with urllib.request.urlopen(req, timeout=config.LLM_TIMEOUT) as r:
            return json.load(r)
    except Exception as e:
        raise LLMError(f"LLM request failed: {e}") from e


def chat(messages: list[dict]) -> str:
    out = _post("/chat/completions", {"model": config.LLM_MODEL, "messages": messages, "temperature": 0.1})
    try:
        return out["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as e:
        raise LLMError("Unexpected LLM response") from e


def embed(texts: list[str], task_type: str = "search_document") -> list[list[float]]:
    """Embed Nomic retrieval inputs; documents and queries must use different task prefixes."""
    if task_type not in {"search_document", "search_query"}:
        raise ValueError("task_type must be search_document or search_query")
    if not texts or any(not isinstance(text, str) or not text.strip() for text in texts):
        raise ValueError("texts must contain non-empty strings")

    inputs = [f"{task_type}: {text.strip()}" for text in texts]
    out = _post("/embeddings", {"model": config.EMBED_MODEL, "input": inputs})
    try:
        vectors = [item["embedding"] for item in out["data"]]
    except (KeyError, TypeError) as e:
        raise LLMError("Unexpected embeddings response") from e

    if len(vectors) != len(texts):
        raise LLMError("Embedding response count does not match input count")

    expected = config.EMBED_DIMENSIONS
    for vector in vectors:
        if not isinstance(vector, list) or len(vector) != expected:
            raise LLMError(f"Invalid embedding dimensions: expected {expected}")
        if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value)
               for value in vector):
            raise LLMError("Embedding contains a non-finite or non-numeric value")
    return vectors
