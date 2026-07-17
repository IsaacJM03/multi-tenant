"""Offshore Rig Predictive Maintenance — Agentic Core skeleton."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI

from app.agents.supervisor import run_supervisor
from app.schemas import MaintenanceDirective, SvmAlert
from app.tools.fixtures import DEMO_ALERTS, EQUIPMENT, PARTS_CATALOG, RAG_CORPUS, TECHNICIANS

app = FastAPI(
    title="Agentic Core Skeleton",
    description="Supervisor + parallel specialists for offshore rig predictive maintenance (foo-bar).",
    version="0.1.0",
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/demo/alerts")
async def demo_alerts() -> dict[str, Any]:
    """Sample SVM payloads you can POST to /api/v1/agent/supervisor/wake."""
    return {
        "count": len(DEMO_ALERTS),
        "alerts": DEMO_ALERTS,
        "hint": "POST any alert object to /api/v1/agent/supervisor/wake",
    }


@app.get("/demo/fixtures")
async def demo_fixtures() -> dict[str, Any]:
    """Peek at the bogus catalogs (equipment, parts, techs, RAG docs)."""
    return {
        "equipment": EQUIPMENT,
        "parts": PARTS_CATALOG,
        "technicians": TECHNICIANS,
        "rag_docs": len(RAG_CORPUS),
    }


@app.post("/api/v1/agent/supervisor/wake", response_model=MaintenanceDirective)
async def wake_supervisor(alert: SvmAlert) -> MaintenanceDirective:
    """SVM webhook entrypoint — wakes the Supervisor Agent."""
    return await run_supervisor(alert)
