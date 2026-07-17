"""Historian Miner — Pinecone RAG (bogus tools)."""

from __future__ import annotations

import json
from typing import Any

from app.llm.groq_client import GroqClient
from app.prompts.system import HISTORIAN_SYSTEM
from app.schemas import SpecialistResult, SvmAlert
from app.tools.pinecone import pinecone_rag_search

HISTORIAN_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "pinecone_rag_search",
            "description": "RAG search over maintenance logs and OEM manuals",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "equipment_id": {"type": "string"},
                    "top_k": {"type": "integer"},
                },
                "required": ["query"],
            },
        },
    },
]


def _stub_findings(alert: SvmAlert) -> dict[str, Any]:
    rag = pinecone_rag_search(
        query=f"{alert.anomaly_class} vibration signature {alert.equipment_id}",
        equipment_id=alert.equipment_id,
        anomaly_class=alert.anomaly_class,
    )
    return {
        "precedents_count": len(rag["matches"]),
        "estimated_remaining_life_days": rag["estimated_remaining_life_days"],
        "summary": (
            f"Found {len(rag['matches'])} similar precedents; "
            f"estimated remaining life ~{rag['estimated_remaining_life_days']} days."
        ),
        "tools": {"pinecone": rag},
    }


async def run_historian_miner(alert: SvmAlert, llm: GroqClient | None = None) -> SpecialistResult:
    llm = llm or GroqClient()
    try:
        if llm.available:
            raw = llm.chat(
                system=HISTORIAN_SYSTEM,
                user=json.dumps(alert.model_dump(mode="json")),
                tools=HISTORIAN_TOOLS,
                tool_impls={"pinecone_rag_search": pinecone_rag_search},
            )
            try:
                findings = json.loads(raw)
            except json.JSONDecodeError:
                findings = {**_stub_findings(alert), "llm_raw": raw}
        else:
            findings = _stub_findings(alert)
        return SpecialistResult(agent="historian_miner", status="ok", findings=findings)
    except Exception as exc:  # noqa: BLE001
        return SpecialistResult(agent="historian_miner", status="error", error=str(exc))
