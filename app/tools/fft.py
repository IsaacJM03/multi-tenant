"""Bogus FFT analysis — defect profiles from fixtures."""

from __future__ import annotations

from typing import Any

from app.tools.fixtures import FFT_PROFILES, anomaly_for, resolve_equipment


def run_fft(
    equipment_id: str,
    vibration_window: dict[str, Any] | None = None,
    anomaly_class: str | None = None,
) -> dict[str, Any]:
    # ponytail: fixture only; swap for real numpy/scipy FFT later
    eid, eq = resolve_equipment(equipment_id)
    hint = anomaly_class
    if vibration_window and not hint:
        hint = vibration_window.get("anomaly_profile")
    anomaly = anomaly_for(eid, hint if isinstance(hint, str) else None)
    profile = dict(FFT_PROFILES.get(anomaly, FFT_PROFILES["bearing_pitting"]))
    return {
        "equipment_id": eid,
        "equipment_name": eq["name"],
        **profile,
        "analysis_notes": (
            f"Dominant peak {profile['dominant_peak_hz']} Hz on {eq['name']} "
            f"matches profile '{anomaly}' (confidence {profile['signal_confidence']})."
        ),
        "source": "bogus_fft",
    }
