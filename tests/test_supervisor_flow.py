"""Happy-path: wake → maintenance_directive shape is valid."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.agents.guardrails import apply_guardrails, stub_synthesize
from app.agents.supervisor import run_supervisor
from app.main import app
from app.schemas import (
    MaintenanceDirective,
    RecommendedAction,
    SpecialistResult,
    SvmAlert,
)


@pytest.fixture
def sample_alert() -> SvmAlert:
    return SvmAlert(
        equipment_id="MP-A-01",
        anomaly_class="bearing_pitting",
        confidence=0.93,
        window_start=datetime(2026, 7, 13, 10, 0, tzinfo=timezone.utc),
        window_end=datetime(2026, 7, 13, 10, 5, tzinfo=timezone.utc),
    )


@pytest.mark.asyncio
async def test_supervisor_flow_produces_valid_directive(sample_alert: SvmAlert) -> None:
    directive = await run_supervisor(sample_alert)
    assert isinstance(directive, MaintenanceDirective)
    assert directive.recommended_action in set(RecommendedAction)
    assert 0.0 <= directive.confidence <= 1.0
    assert directive.draft_work_order is None or directive.draft_work_order.auto_approved is False


def test_wake_endpoint(sample_alert: SvmAlert) -> None:
    client = TestClient(app)
    resp = client.post(
        "/api/v1/agent/supervisor/wake",
        json=sample_alert.model_dump(mode="json"),
    )
    assert resp.status_code == 200
    body = resp.json()
    MaintenanceDirective.model_validate(body)
    assert body["recommended_action"] in {a.value for a in RecommendedAction}


def test_shutdown_guardrail_coercion() -> None:
    alert = SvmAlert(
        equipment_id="MP-A-01",
        anomaly_class="minor_imbalance",  # not critical
        confidence=0.99,
        window_start=datetime(2026, 7, 13, 10, 0, tzinfo=timezone.utc),
        window_end=datetime(2026, 7, 13, 10, 5, tzinfo=timezone.utc),
    )
    results = [
        SpecialistResult(
            agent="signal_specialist",
            status="ok",
            findings={"signal_confidence": 0.99, "summary": "high vib"},
        ),
        SpecialistResult(agent="historian_miner", status="timeout", error="timed out"),
        SpecialistResult(
            agent="logistics_coordinator",
            status="ok",
            findings={"summary": "parts ok"},
        ),
    ]
    # Fake an illegal LLM shutdown recommendation
    bad = MaintenanceDirective(
        failure_mode="minor_imbalance",
        confirmed=True,
        confidence=0.99,
        evidence=[
            {"source": "signal_specialist", "summary": "high vib", "confidence": 0.99},
            {"source": "historian_miner", "summary": "fabricated!", "confidence": 0.5},
        ],
        recommended_action=RecommendedAction.IMMEDIATE_SHUTDOWN,
        disagreements=[],
        draft_work_order=None,
    )
    fixed = apply_guardrails(bad, alert, results)
    assert fixed.recommended_action == RecommendedAction.SCHEDULE_MAINTENANCE
    assert any("coerced_immediate_shutdown" in f for f in fixed.guardrail_flags)
    assert all(e.source != "historian_miner" for e in fixed.evidence)


def test_stub_synthesize_shape(sample_alert: SvmAlert) -> None:
    results = [
        SpecialistResult(
            agent="signal_specialist",
            status="ok",
            findings={
                "matched_defect": "bearing_pitting",
                "signal_confidence": 0.91,
                "summary": "FFT confirms BPFO",
            },
        ),
        SpecialistResult(
            agent="historian_miner",
            status="ok",
            findings={"summary": "14 day remaining life"},
        ),
        SpecialistResult(
            agent="logistics_coordinator",
            status="ok",
            findings={"summary": "parts in stock"},
        ),
    ]
    directive = stub_synthesize(sample_alert, results)
    assert directive.recommended_action == RecommendedAction.IMMEDIATE_SHUTDOWN
    assert directive.confirmed is True
    assert len(directive.evidence) == 3
