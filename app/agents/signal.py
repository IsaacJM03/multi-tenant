"""Signal Specialist — TimescaleDB + FFT (bogus tools)."""

from __future__ import annotations

import json
from typing import Any

from app.llm.groq_client import GroqClient
from app.prompts.system import SIGNAL_SYSTEM
from app.schemas import SpecialistResult, SvmAlert
from app.tools.fft import run_fft
from app.tools.timescale import query_timescale

SIGNAL_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "query_timescale",
            "description": "Query TimescaleDB for a vibration/temperature window",
            "parameters": {
                "type": "object",
                "properties": {
                    "equipment_id": {"type": "string"},
                    "window_start": {"type": "string"},
                    "window_end": {"type": "string"},
                },
                "required": ["equipment_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_fft",
            "description": "Run FFT on a vibration window to confirm defect frequencies",
            "parameters": {
                "type": "object",
                "properties": {
                    "equipment_id": {"type": "string"},
                },
                "required": ["equipment_id"],
            },
        },
    },
]


def _tool_impls() -> dict[str, Any]:
    return {
        "query_timescale": query_timescale,
        "run_fft": run_fft,
    }


def _stub_findings(alert: SvmAlert) -> dict[str, Any]:
    window = query_timescale(
        alert.equipment_id,
        alert.window_start.isoformat(),
        alert.window_end.isoformat(),
        anomaly_class=alert.anomaly_class,
    )
    fft = run_fft(alert.equipment_id, window, anomaly_class=alert.anomaly_class)
    return {
        "matched_defect": fft["matched_defect"],
        "signal_confidence": fft["signal_confidence"],
        "dominant_peak_hz": fft["dominant_peak_hz"],
        "summary": (
            f"FFT peak at {fft['dominant_peak_hz']} Hz matches "
            f"{fft['matched_defect']} (confidence {fft['signal_confidence']})."
        ),
        "tools": {"timescale": window, "fft": fft},
    }


async def run_signal_specialist(alert: SvmAlert, llm: GroqClient | None = None) -> SpecialistResult:
    llm = llm or GroqClient()
    try:
        if llm.available:
            raw = llm.chat(
                system=SIGNAL_SYSTEM,
                user=json.dumps(alert.model_dump(mode="json")),
                tools=SIGNAL_TOOLS,
                tool_impls=_tool_impls(),
            )
            try:
                findings = json.loads(raw)
            except json.JSONDecodeError:
                findings = {**_stub_findings(alert), "llm_raw": raw}
        else:
            findings = _stub_findings(alert)
        return SpecialistResult(agent="signal_specialist", status="ok", findings=findings)
    except Exception as exc:  # noqa: BLE001 — surface as specialist error
        return SpecialistResult(agent="signal_specialist", status="error", error=str(exc))
