"""Hybrid retrieval: BM25 keyword search (SQLite FTS5) + optional dense vectors, merged with Reciprocal Rank Fusion."""
import json
import logging
import math
import re

from . import llm

logger = logging.getLogger(__name__)

STOP = {"the", "a", "an", "and", "or", "of", "to", "is", "in", "on", "for", "with", "it", "this", "that", "are", "be", "i", "my",
        "what", "which", "why", "how", "should", "buy", "does", "do"}
RRF_K = 60


def fts_query(q: str) -> str:
    """Make a safe FTS5 query: quoted words joined by OR (user text can never inject FTS syntax)."""
    toks = [t for t in re.findall(r"\w+", q.lower()) if len(t) > 1 and t not in STOP]
    return " OR ".join(f'"{t}"' for t in dict.fromkeys(toks))


def _filters(product, country):
    sql, args = "", []
    if product:
        sql += " AND instr(lower(d.product), ?) > 0"
        args.append(product.lower())
    if country:
        sql += " AND lower(d.country) = ?"
        args.append(country.lower())
    return sql, args


COLS = "c.id, c.text, c.embedding, d.title, d.url, d.source_type, d.published"


def bm25(c, query, k, product=None, country=None):
    """Retrieve lexical matches using SQLite FTS5's built-in BM25 ranker.

    FTS5 returns lower (more negative) BM25 values for better matches, so
    ORDER BY bm25(chunks_fts) uses ascending order. Query text is converted
    to quoted tokens by fts_query() rather than passed as raw FTS syntax.
    """
    if k <= 0:
        return []
    fq = fts_query(query)
    if not fq:
        return []
    f, args = _filters(product, country)
    rows = c.execute(f"SELECT {COLS} FROM chunks_fts JOIN chunks c ON c.id = chunks_fts.rowid JOIN docs d ON d.id = c.doc_id "
                     f"WHERE chunks_fts MATCH ?{f} ORDER BY bm25(chunks_fts) LIMIT ?", [fq, *args, k]).fetchall()
    return [dict(r) for r in rows]


def _validated_vector(vector, name):
    """Return a finite float tuple; reject malformed vectors before doing arithmetic."""
    if not isinstance(vector, (list, tuple)) or not vector:
        raise ValueError(f"{name} must be a non-empty list or tuple")
    values = []
    for value in vector:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must contain only finite numeric values")
        try:
            number = float(value)
        except (OverflowError, ValueError) as exc:
            raise ValueError(f"{name} must contain only finite numeric values") from exc
        if not math.isfinite(number):
            raise ValueError(f"{name} must contain only finite numeric values")
        values.append(number)
    return tuple(values)


def cosine(a, b):
    """Cosine similarity for equal-length finite vectors; zero vectors return 0.0.

    Normalize each input before the dot product to reduce overflow/underflow risk.
    A dimension mismatch is a data-contract error and raises ValueError.
    """
    a = _validated_vector(a, "a")
    b = _validated_vector(b, "b")
    if len(a) != len(b):
        raise ValueError(f"vector dimensions must match: {len(a)} != {len(b)}")

    norm_a, norm_b = math.hypot(*a), math.hypot(*b)
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0

    unit_a = (value / norm_a for value in a)
    unit_b = (value / norm_b for value in b)
    similarity = math.fsum(x * y for x, y in zip(unit_a, unit_b))
    # Floating-point rounding can produce values infinitesimally outside [-1, 1].
    return max(-1.0, min(1.0, similarity))


def dense(c, query, k, product=None, country=None):
    """Brute-force cosine over stored vectors: fine up to a few thousand chunks (pure Python, zero cost)."""
    if not llm.embeddings_enabled():
        return []
    qv = llm.embed([query], task_type="search_query")[0]
    # Validate the query once even when the index is empty.
    _validated_vector(qv, "query vector")
    f, args = _filters(product, country)
    rows = c.execute(f"SELECT {COLS} FROM chunks c JOIN docs d ON d.id = c.doc_id WHERE c.embedding IS NOT NULL{f}", args).fetchall()
    scored = []
    for row in rows:
        record = dict(row)
        try:
            vector = json.loads(record["embedding"])
            score = cosine(qv, vector)
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            logger.warning("Skipping invalid stored embedding for chunk_id=%s: %s", record["id"], exc)
            continue
        scored.append((score, record))
    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [record for score, record in scored[:k] if score > 0]


def search(c, query, k=5, product=None, country=None):
    """Return up to k chunks, best first, with which retrievers found them."""
    lists = {"keyword": bm25(c, query, k * 3, product, country)}
    try:
        lists["vector"] = dense(c, query, k * 3, product, country)
    except llm.LLMError:
        lists["vector"] = []
    fused, by_id = {}, {}
    for name, rows in lists.items():
        for rank, r in enumerate(rows):
            fused[r["id"]] = fused.get(r["id"], 0) + 1 / (RRF_K + rank + 1)
            by_id.setdefault(r["id"], {**r, "via": []})["via"].append(name)
    best = sorted(fused, key=fused.get, reverse=True)[:k]
    return [{**{kk: v for kk, v in by_id[i].items() if kk != "embedding"}, "score": round(fused[i], 5)} for i in best]
