# Agentic Core Skeleton (Foo-Bar)

Minimal Python FastAPI app that implements a **Supervisor + parallel specialists**
workflow for offshore-rig predictive maintenance.

This is a skeleton: every tool returns hardcoded bogus data. Prove the
orchestration loop works — nothing more.

## Flow

1. SVM webhook hits `POST /api/v1/agent/supervisor/wake`
2. Supervisor dispatches three specialists in parallel (`asyncio.gather`)
   - **Signal Specialist** — bogus TimescaleDB + FFT
   - **Historian Miner** — bogus Pinecone RAG
   - **Logistics Coordinator** — bogus CMMS inventory/schedule
3. Supervisor synthesizes a `maintenance_directive` JSON (Groq if configured,
   deterministic stub otherwise)
4. Guardrails coerce illegal `IMMEDIATE_SHUTDOWN` and strip fabricated evidence

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional: set GROQ_API_KEY for live LLM calls
```

## Run

```bash
uvicorn app.main:app --reload
```

Example wake:

```bash
curl -s http://127.0.0.1:8000/api/v1/agent/supervisor/wake \
  -H 'Content-Type: application/json' \
  -d '{
    "equipment_id": "MP-A-01",
    "anomaly_class": "bearing_pitting",
    "confidence": 0.93,
    "window_start": "2026-07-13T10:00:00Z",
    "window_end": "2026-07-13T10:05:00Z"
  }' | python3 -m json.tool
```

## Test

```bash
pytest -q
```

Works without `GROQ_API_KEY` (uses stub synthesis + fixture tools).
