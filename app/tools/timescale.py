"""Bogus TimescaleDB query — hardcoded vibration windows from fixtures."""

from __future__ import annotations

from typing import Any

from app.tools.fixtures import VIBRATION_SERIES, anomaly_for, resolve_equipment


def query_timescale(
    equipment_id: str,
    window_start: str | None = None,
    window_end: str | None = None,
    anomaly_class: str | None = None,
) -> dict[str, Any]:
    # ponytail: fixture only; swap for real TimescaleDB SQL later
    eid, eq = resolve_equipment(equipment_id)
    anomaly = anomaly_for(eid, anomaly_class)
    tags = VIBRATION_SERIES.get(anomaly, VIBRATION_SERIES["bearing_pitting"])
    return {
        "equipment_id": eid,
        "equipment_name": eq["name"],
        "asset_class": eq["asset_class"],
        "location": eq["location"],
        "window_start": window_start or "2026-07-13T10:00:00Z",
        "window_end": window_end or "2026-07-13T10:05:00Z",
        "sample_rate_hz": 25600,
        "anomaly_profile": anomaly,
        "tags": tags,
        "row_count": sum(len(t["values"]) for t in tags),
        "source": "bogus_timescale",
    }
