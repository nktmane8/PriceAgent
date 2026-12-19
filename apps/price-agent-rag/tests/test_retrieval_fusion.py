"""Deterministic tests for reciprocal-rank fusion in hybrid retrieval."""

from ragapp import retrieve


def row(chunk_id, title):
    return {"id": chunk_id, "text": title, "embedding": None, "title": title,
            "url": "", "source_type": "catalogue", "published": ""}


def test_rrf_rewards_documents_ranked_well_by_both_retrievers(monkeypatch):
    keyword = [row(1, "AX100 official"), row(2, "AX100 retailer"), row(3, "Samsung battery")]
    vector = [row(2, "AX100 retailer"), row(4, "5000 mAh phone"), row(1, "AX100 official")]
    monkeypatch.setattr(retrieve, "bm25", lambda *args, **kwargs: keyword)
    monkeypatch.setattr(retrieve, "dense", lambda *args, **kwargs: vector)

    hits = retrieve.search(None, "Samsung AX100 battery", k=5)

    assert [hit["id"] for hit in hits[:2]] == [2, 1]
    assert set(hits[0]["via"]) == {"keyword", "vector"}
    assert set(hits[1]["via"]) == {"keyword", "vector"}
    assert hits[0]["score"] == round(1 / 62 + 1 / 61, 5)
    assert hits[1]["score"] == round(1 / 61 + 1 / 63, 5)


def test_rrf_keeps_documents_found_by_only_one_retriever(monkeypatch):
    keyword = [row(1, "Exact SKU match")]
    vector = [row(2, "Semantically related battery")]
    monkeypatch.setattr(retrieve, "bm25", lambda *args, **kwargs: keyword)
    monkeypatch.setattr(retrieve, "dense", lambda *args, **kwargs: vector)

    hits = retrieve.search(None, "AX100 battery", k=5)

    assert {hit["id"] for hit in hits} == {1, 2}
    assert hits[0]["via"] == ["keyword"]
    assert hits[1]["via"] == ["vector"]


def test_rrf_gracefully_handles_empty_keyword_results(monkeypatch):
    monkeypatch.setattr(retrieve, "bm25", lambda *args, **kwargs: [])
    monkeypatch.setattr(retrieve, "dense", lambda *args, **kwargs: [row(9, "Semantic result")])

    hits = retrieve.search(None, "long battery life", k=3)

    assert len(hits) == 1
    assert hits[0]["id"] == 9
    assert hits[0]["via"] == ["vector"]


def test_rrf_gracefully_handles_empty_vector_results(monkeypatch):
    monkeypatch.setattr(retrieve, "bm25", lambda *args, **kwargs: [row(7, "Exact SKU result")])
    monkeypatch.setattr(retrieve, "dense", lambda *args, **kwargs: [])

    hits = retrieve.search(None, "AX100", k=3)

    assert len(hits) == 1
    assert hits[0]["id"] == 7
    assert hits[0]["via"] == ["keyword"]


def test_rrf_returns_unique_chunk_ids_and_respects_limit(monkeypatch):
    keyword = [row(1, "first"), row(2, "second"), row(3, "third")]
    vector = [row(2, "second"), row(3, "third"), row(4, "fourth")]
    monkeypatch.setattr(retrieve, "bm25", lambda *args, **kwargs: keyword)
    monkeypatch.setattr(retrieve, "dense", lambda *args, **kwargs: vector)

    hits = retrieve.search(None, "product", k=2)

    assert len(hits) == 2
    assert len({hit["id"] for hit in hits}) == 2
    assert {hit["id"] for hit in hits} == {2, 3}
