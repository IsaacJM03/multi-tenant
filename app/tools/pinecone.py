"""Bogus Pinecone RAG — corpus search over fixtures."""

from __future__ import annotations

from typing import Any

from app.tools.fixtures import RAG_CORPUS, REMAINING_LIFE_DAYS, anomaly_for, resolve_equipment


def pinecone_rag_search(
    query: str,
    equipment_id: str | None = None,
    top_k: int = 5,
    anomaly_class: str | None = None,
) -> dict[str, Any]:
    # ponytail: fixture only; swap for real Pinecone + embeddings later
    eid, eq = resolve_equipment(equipment_id)
    anomaly = anomaly_for(eid, anomaly_class)
    q = (query or "").lower()

    scored: list[dict[str, Any]] = []
    for hit in RAG_CORPUS:
        score = float(hit["score"])
        meta = hit["metadata"]
        # naive boost so different queries/equipment surface different docs
        if meta.get("failure_mode") == anomaly:
            score += 0.08
        if meta.get("asset_id") in (eid, "OEM"):
            score += 0.05
        if any(tok in hit["text"].lower() for tok in q.split() if len(tok) > 3):
            score += 0.03
        scored.append({**hit, "score": round(min(score, 0.99), 3)})

    scored.sort(key=lambda h: h["score"], reverse=True)
    matches = scored[: max(1, top_k)]

    return {
        "query": query,
        "equipment_id": eid,
        "equipment_name": eq["name"],
        "anomaly_class": anomaly,
        "top_k": top_k,
        "matches": matches,
        "corpus_size": len(RAG_CORPUS),
        "estimated_remaining_life_days": REMAINING_LIFE_DAYS.get(anomaly, 14),
        "source": "bogus_pinecone",
    }
