import json

import pytest

from ragapp import config, llm


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.payload


def configure(monkeypatch):
    monkeypatch.setattr(config, "LLM_BASE_URL", "http://localhost:11434/v1")
    monkeypatch.setattr(config, "LLM_MODEL", "llama3.2:3b")
    monkeypatch.setattr(config, "LLM_API_KEY", "local-test-key")
    monkeypatch.setattr(config, "LLM_TIMEOUT", 17)


def test_chat_uses_openai_compatible_ollama_contract(monkeypatch):
    configure(monkeypatch)
    seen = {}

    def fake_urlopen(request, timeout):
        seen["url"] = request.full_url
        seen["payload"] = json.loads(request.data)
        seen["authorization"] = request.get_header("Authorization")
        seen["timeout"] = timeout
        return FakeResponse({"choices": [{"message": {"content": "Grounded answer [1]"}}]})

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)

    result = llm.chat([{"role": "user", "content": "Explain the price change."}])

    assert result == "Grounded answer [1]"
    assert seen == {
        "url": "http://localhost:11434/v1/chat/completions",
        "payload": {
            "model": "llama3.2:3b",
            "messages": [{"role": "user", "content": "Explain the price change."}],
            "temperature": 0.1,
        },
        "authorization": "Bearer local-test-key",
        "timeout": 17,
    }


def test_embeddings_use_document_prefix_and_validate_dimensions(monkeypatch):
    configure(monkeypatch)
    monkeypatch.setattr(config, "EMBED_MODEL", "nomic-embed-text")
    monkeypatch.setattr(config, "EMBED_DIMENSIONS", 2)
    seen = {}

    def fake_urlopen(request, timeout):
        seen["url"] = request.full_url
        seen["payload"] = json.loads(request.data)
        return FakeResponse({"data": [{"embedding": [0.1, 0.2]}, {"embedding": [0.3, 0.4]}]})

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)

    vectors = llm.embed(["first chunk", "second chunk"])

    assert seen["url"] == "http://localhost:11434/v1/embeddings"
    assert seen["payload"] == {
        "model": "nomic-embed-text",
        "input": ["search_document: first chunk", "search_document: second chunk"],
    }
    assert vectors == [[0.1, 0.2], [0.3, 0.4]]


def test_embeddings_use_query_prefix(monkeypatch):
    configure(monkeypatch)
    monkeypatch.setattr(config, "EMBED_MODEL", "nomic-embed-text")
    monkeypatch.setattr(config, "EMBED_DIMENSIONS", 2)
    seen = {}

    def fake_urlopen(request, timeout):
        seen["payload"] = json.loads(request.data)
        return FakeResponse({"data": [{"embedding": [0.1, 0.2]}]})

    monkeypatch.setattr(llm.urllib.request, "urlopen", fake_urlopen)
    assert llm.embed(["battery life"], task_type="search_query") == [[0.1, 0.2]]
    assert seen["payload"]["input"] == ["search_query: battery life"]


@pytest.mark.parametrize("payload, message", [
    ({"data": [{"embedding": [0.1]}]}, "dimensions"),
    ({"data": [{"embedding": [0.1, 0.2]}, {"embedding": [0.3, 0.4]}]}, "count"),
    ({"data": [{"embedding": [0.1, float("nan")]}]}, "non-finite"),
])
def test_embedding_contract_rejects_invalid_vectors(monkeypatch, payload, message):
    configure(monkeypatch)
    monkeypatch.setattr(config, "EMBED_MODEL", "nomic-embed-text")
    monkeypatch.setattr(config, "EMBED_DIMENSIONS", 2)
    monkeypatch.setattr(llm, "_post", lambda *args: payload)

    with pytest.raises(llm.LLMError, match=message):
        llm.embed(["one"])


def test_embedding_rejects_invalid_task_type_and_empty_text():
    with pytest.raises(ValueError, match="task_type"):
        llm.embed(["text"], task_type="classification")
    with pytest.raises(ValueError, match="non-empty"):
        llm.embed(["  "])


def test_chat_rejects_unexpected_provider_response(monkeypatch):
    configure(monkeypatch)
    monkeypatch.setattr(llm.urllib.request, "urlopen", lambda *a, **k: FakeResponse({"unexpected": True}))

    with pytest.raises(llm.LLMError, match="Unexpected LLM response"):
        llm.chat([{"role": "user", "content": "hello"}])


def test_provider_transport_failure_is_normalized(monkeypatch):
    configure(monkeypatch)

    def fail(*args, **kwargs):
        raise OSError("connection refused")

    monkeypatch.setattr(llm.urllib.request, "urlopen", fail)

    with pytest.raises(llm.LLMError, match="LLM request failed"):
        llm.chat([{"role": "user", "content": "hello"}])
