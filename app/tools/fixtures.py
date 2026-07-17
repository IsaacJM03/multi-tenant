"""Shared bogus fixture catalog for the agentic-core skeleton.

Keyed by equipment_id so different wake payloads yield different (still fake) data.
Unknown IDs fall back to MP-A-01.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Equipment registry
# ---------------------------------------------------------------------------

EQUIPMENT: dict[str, dict[str, Any]] = {
    "MP-A-01": {
        "name": "Mud Pump A",
        "asset_class": "mud_pump",
        "location": "Rig-12 / Pump Room",
        "oem": "National Oilwell Varco",
        "default_anomaly": "bearing_pitting",
        "critical_parts": ["SKF-6322", "SEAL-KIT-MP-A"],
    },
    "MP-B-02": {
        "name": "Mud Pump B",
        "asset_class": "mud_pump",
        "location": "Rig-12 / Pump Room",
        "oem": "National Oilwell Varco",
        "default_anomaly": "shaft_misalignment",
        "critical_parts": ["SKF-6322", "COUPLING-FLEX-4"],
    },
    "TDS-01": {
        "name": "Top Drive System",
        "asset_class": "top_drive",
        "location": "Rig-12 / Derrick",
        "oem": "Tesco",
        "default_anomaly": "bearing_pitting",
        "critical_parts": ["SKF-22316", "GEAR-OIL-EP220"],
    },
    "SHAKER-03": {
        "name": "Shale Shaker 3",
        "asset_class": "solids_control",
        "location": "Rig-12 / Solids Control",
        "oem": "MI-SWACO",
        "default_anomaly": "cavitation_severe",
        "critical_parts": ["SCREEN-API-200", "VIB-MOTOR-BRG"],
    },
    "GEN-02": {
        "name": "Diesel Generator 2",
        "asset_class": "power",
        "location": "Rig-12 / Engine Room",
        "oem": "Caterpillar",
        "default_anomaly": "minor_imbalance",
        "critical_parts": ["FILTER-OIL-CAT", "BELT-ALT-V"],
    },
}

# ---------------------------------------------------------------------------
# FFT / defect profiles by anomaly class
# ---------------------------------------------------------------------------

FFT_PROFILES: dict[str, dict[str, Any]] = {
    "bearing_pitting": {
        "defect_frequencies_hz": {"bpfo": 87.4, "bpfi": 132.1, "bsf": 57.2, "ftf": 11.8},
        "dominant_peak_hz": 87.4,
        "matched_defect": "bearing_pitting",
        "signal_confidence": 0.91,
        "harmonics_detected": [87.4, 174.8, 262.2],
        "sidebands_hz": [75.6, 99.2],
        "rms_velocity_mm_s": 7.8,
        "crest_factor": 4.2,
    },
    "shaft_misalignment": {
        "defect_frequencies_hz": {"1x": 29.5, "2x": 59.0, "3x": 88.5},
        "dominant_peak_hz": 59.0,
        "matched_defect": "shaft_misalignment",
        "signal_confidence": 0.88,
        "harmonics_detected": [29.5, 59.0, 88.5, 118.0],
        "sidebands_hz": [],
        "rms_velocity_mm_s": 6.1,
        "crest_factor": 3.1,
        "phase_diff_deg": 178,
    },
    "cavitation_severe": {
        "defect_frequencies_hz": {"broadband_center": 4200.0, "blade_pass": 246.0},
        "dominant_peak_hz": 4200.0,
        "matched_defect": "cavitation_severe",
        "signal_confidence": 0.86,
        "harmonics_detected": [246.0, 492.0],
        "sidebands_hz": [],
        "rms_velocity_mm_s": 9.4,
        "crest_factor": 5.8,
        "high_freq_energy_pct": 72.0,
    },
    "minor_imbalance": {
        "defect_frequencies_hz": {"1x": 30.0},
        "dominant_peak_hz": 30.0,
        "matched_defect": "minor_imbalance",
        "signal_confidence": 0.62,
        "harmonics_detected": [30.0],
        "sidebands_hz": [],
        "rms_velocity_mm_s": 2.4,
        "crest_factor": 2.0,
    },
}

# ---------------------------------------------------------------------------
# Vibration windows (short series — still foo-bar, just denser)
# ---------------------------------------------------------------------------

VIBRATION_SERIES: dict[str, list[dict[str, Any]]] = {
    "bearing_pitting": [
        {
            "tag": "VIB_X",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.12, 0.15, 0.41, 0.88, 1.02, 0.95, 0.40, 0.55, 0.92, 1.10, 0.87, 0.33],
        },
        {
            "tag": "VIB_Y",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.10, 0.14, 0.38, 0.79, 0.91, 0.84, 0.35, 0.48, 0.80, 0.98, 0.76, 0.30],
        },
        {
            "tag": "VIB_Z",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.08, 0.11, 0.22, 0.45, 0.52, 0.49, 0.20, 0.28, 0.44, 0.55, 0.41, 0.18],
        },
        {
            "tag": "TEMP_BRG",
            "unit": "C",
            "quality_code": "GOOD",
            "values": [62.1, 62.4, 63.0, 64.2, 65.1, 65.0, 64.8, 65.3, 66.0, 66.4, 66.2, 65.9],
        },
        {
            "tag": "RPM",
            "unit": "rpm",
            "quality_code": "GOOD",
            "values": [1770, 1772, 1768, 1771, 1769, 1770, 1773, 1771, 1768, 1770, 1772, 1771],
        },
    ],
    "shaft_misalignment": [
        {
            "tag": "VIB_X",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.22, 0.45, 0.21, 0.48, 0.23, 0.50, 0.20, 0.47, 0.24, 0.49, 0.22, 0.46],
        },
        {
            "tag": "VIB_Y",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.20, 0.42, 0.19, 0.44, 0.21, 0.46, 0.18, 0.43, 0.22, 0.45, 0.20, 0.42],
        },
        {
            "tag": "TEMP_BRG",
            "unit": "C",
            "quality_code": "GOOD",
            "values": [58.0, 58.2, 58.5, 58.8, 59.0, 59.1, 59.0, 59.2, 59.4, 59.3, 59.1, 59.0],
        },
        {
            "tag": "RPM",
            "unit": "rpm",
            "quality_code": "GOOD",
            "values": [1770] * 12,
        },
    ],
    "cavitation_severe": [
        {
            "tag": "VIB_X",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.55, 0.72, 0.61, 0.90, 1.20, 0.85, 0.70, 1.05, 0.95, 1.15, 0.80, 0.68],
        },
        {
            "tag": "PRESSURE_SUCTION",
            "unit": "bar",
            "quality_code": "UNCERTAIN",
            "values": [1.2, 0.9, 1.1, 0.7, 0.5, 0.8, 1.0, 0.6, 0.4, 0.7, 0.9, 1.1],
        },
        {
            "tag": "TEMP_BRG",
            "unit": "C",
            "quality_code": "GOOD",
            "values": [70.0, 71.2, 72.5, 73.8, 75.0, 74.6, 74.0, 75.2, 76.1, 75.8, 75.0, 74.4],
        },
    ],
    "minor_imbalance": [
        {
            "tag": "VIB_X",
            "unit": "g",
            "quality_code": "GOOD",
            "values": [0.18, 0.19, 0.17, 0.20, 0.18, 0.19, 0.18, 0.21, 0.19, 0.18, 0.20, 0.19],
        },
        {
            "tag": "TEMP_BRG",
            "unit": "C",
            "quality_code": "GOOD",
            "values": [55.0, 55.1, 55.0, 55.2, 55.1, 55.0, 55.1, 55.2, 55.1, 55.0, 55.1, 55.0],
        },
        {
            "tag": "RPM",
            "unit": "rpm",
            "quality_code": "GOOD",
            "values": [1800] * 12,
        },
    ],
}

# ---------------------------------------------------------------------------
# RAG corpus
# ---------------------------------------------------------------------------

RAG_CORPUS: list[dict[str, Any]] = [
    {
        "id": "log-2019-04-12",
        "score": 0.89,
        "text": (
            "Mud pump A bearing outer-race pitting; replaced SKF 6322. "
            "Mean time to failure after similar signature: 14 days."
        ),
        "metadata": {
            "asset_id": "MP-A-01",
            "failure_mode": "bearing_pitting",
            "date": "2019-04-12",
            "rig": "Rig-07",
        },
    },
    {
        "id": "oem-skf-6322",
        "score": 0.84,
        "text": (
            "OEM manual: BPFO peak at ~1x ball-pass outer race indicates "
            "outer-race fatigue. Recommend schedule replacement within 72h."
        ),
        "metadata": {
            "asset_id": "OEM",
            "failure_mode": "bearing_pitting",
            "date": "2022-01-01",
            "doc_type": "oem_manual",
        },
    },
    {
        "id": "log-2021-11-03",
        "score": 0.77,
        "text": (
            "Similar vibration envelope on Rig-07; delayed maintenance led "
            "to secondary shaft wear. Estimated remaining life: 10–18 days."
        ),
        "metadata": {
            "asset_id": "MP-A-01",
            "failure_mode": "bearing_pitting",
            "date": "2021-11-03",
            "rig": "Rig-07",
        },
    },
    {
        "id": "log-2020-06-18",
        "score": 0.81,
        "text": (
            "Mud Pump B coupling angular misalignment (2x RPM dominant). "
            "Realignment restored baseline within one shift. No parts consumed."
        ),
        "metadata": {
            "asset_id": "MP-B-02",
            "failure_mode": "shaft_misalignment",
            "date": "2020-06-18",
            "rig": "Rig-12",
        },
    },
    {
        "id": "oem-alignment-guide",
        "score": 0.79,
        "text": (
            "OEM alignment guide: 2x running-speed peak with ~180° axial phase "
            "difference indicates angular misalignment. Tolerance: 0.05 mm/100 mm."
        ),
        "metadata": {
            "asset_id": "OEM",
            "failure_mode": "shaft_misalignment",
            "date": "2021-03-15",
            "doc_type": "oem_manual",
        },
    },
    {
        "id": "log-2023-02-09",
        "score": 0.86,
        "text": (
            "Shale shaker cavitation event after screen blinding. High-frequency "
            "energy spike; suction pressure collapsed. Screens replaced; motor bearings inspected."
        ),
        "metadata": {
            "asset_id": "SHAKER-03",
            "failure_mode": "cavitation_severe",
            "date": "2023-02-09",
            "rig": "Rig-12",
        },
    },
    {
        "id": "oem-cavitation-note",
        "score": 0.74,
        "text": (
            "OEM note: broadband energy above 3 kHz with blade-pass harmonics "
            "suggests severe cavitation. Immediate flow/pressure check required."
        ),
        "metadata": {
            "asset_id": "OEM",
            "failure_mode": "cavitation_severe",
            "date": "2020-09-01",
            "doc_type": "oem_manual",
        },
    },
    {
        "id": "log-2024-01-22",
        "score": 0.70,
        "text": (
            "Generator 2 mild 1x imbalance after belt change. Soft-foot correction "
            "reduced RMS from 2.8 to 1.1 mm/s. Monitor for 7 days."
        ),
        "metadata": {
            "asset_id": "GEN-02",
            "failure_mode": "minor_imbalance",
            "date": "2024-01-22",
            "rig": "Rig-12",
        },
    },
    {
        "id": "log-2018-08-30",
        "score": 0.72,
        "text": (
            "Top drive SKF 22316 inner-race defect; BPFI dominant. "
            "Emergency change-out at 48h. Spares lead time from shore: 5 days."
        ),
        "metadata": {
            "asset_id": "TDS-01",
            "failure_mode": "bearing_pitting",
            "date": "2018-08-30",
            "rig": "Rig-05",
        },
    },
    {
        "id": "procedure-wo-bearing",
        "score": 0.68,
        "text": (
            "Procedure PM-BRG-01: Isolate, lockout, drain oil, pull housing, "
            "inspect races, install heated bearing, torque to OEM spec, vibration baseline."
        ),
        "metadata": {
            "asset_id": "OEM",
            "failure_mode": "bearing_pitting",
            "date": "2023-05-01",
            "doc_type": "procedure",
        },
    },
]

REMAINING_LIFE_DAYS: dict[str, int] = {
    "bearing_pitting": 14,
    "shaft_misalignment": 30,
    "cavitation_severe": 3,
    "minor_imbalance": 90,
}

# ---------------------------------------------------------------------------
# CMMS parts + techs
# ---------------------------------------------------------------------------

PARTS_CATALOG: dict[str, dict[str, Any]] = {
    "SKF-6322": {
        "description": "Deep groove ball bearing SKF 6322",
        "quantity_on_hand": 2,
        "warehouse": "RIG-STORE-01",
        "unit_cost_usd": 185.0,
        "compatible_equipment": ["MP-A-01", "MP-B-02"],
    },
    "SKF-22316": {
        "description": "Spherical roller bearing SKF 22316",
        "quantity_on_hand": 0,
        "warehouse": "SHORE-WH-A",
        "unit_cost_usd": 420.0,
        "compatible_equipment": ["TDS-01"],
        "lead_time_days": 5,
    },
    "SEAL-KIT-MP-A": {
        "description": "Mud pump A mechanical seal kit",
        "quantity_on_hand": 4,
        "warehouse": "RIG-STORE-01",
        "unit_cost_usd": 95.0,
        "compatible_equipment": ["MP-A-01"],
    },
    "COUPLING-FLEX-4": {
        "description": "Flexible coupling element size 4",
        "quantity_on_hand": 1,
        "warehouse": "RIG-STORE-01",
        "unit_cost_usd": 210.0,
        "compatible_equipment": ["MP-B-02"],
    },
    "SCREEN-API-200": {
        "description": "Shaker screen API 200",
        "quantity_on_hand": 12,
        "warehouse": "RIG-STORE-02",
        "unit_cost_usd": 65.0,
        "compatible_equipment": ["SHAKER-03"],
    },
    "VIB-MOTOR-BRG": {
        "description": "Shaker vibrator motor bearing set",
        "quantity_on_hand": 1,
        "warehouse": "RIG-STORE-02",
        "unit_cost_usd": 140.0,
        "compatible_equipment": ["SHAKER-03"],
    },
    "FILTER-OIL-CAT": {
        "description": "Cat oil filter (generator)",
        "quantity_on_hand": 8,
        "warehouse": "RIG-STORE-01",
        "unit_cost_usd": 28.0,
        "compatible_equipment": ["GEN-02"],
    },
    "BELT-ALT-V": {
        "description": "Alternator V-belt",
        "quantity_on_hand": 3,
        "warehouse": "RIG-STORE-01",
        "unit_cost_usd": 22.0,
        "compatible_equipment": ["GEN-02"],
    },
    "GEAR-OIL-EP220": {
        "description": "EP 220 gear oil (20L)",
        "quantity_on_hand": 6,
        "warehouse": "RIG-STORE-01",
        "unit_cost_usd": 55.0,
        "compatible_equipment": ["TDS-01"],
    },
}

TECHNICIANS: list[dict[str, Any]] = [
    {
        "id": "TECH-042",
        "name": "Amina Okello",
        "skills": ["rotating_equipment", "alignment"],
        "available_from": "2026-07-14T08:00:00Z",
        "shift": "day",
        "certifications": ["API-RP-7L", "laser_alignment"],
    },
    {
        "id": "TECH-017",
        "name": "Jonas Berg",
        "skills": ["rotating_equipment", "electrical"],
        "available_from": "2026-07-15T20:00:00Z",
        "shift": "night",
        "certifications": ["HV_switchgear"],
    },
    {
        "id": "TECH-055",
        "name": "Priya Nair",
        "skills": ["solids_control", "hydraulics"],
        "available_from": "2026-07-14T06:00:00Z",
        "shift": "day",
        "certifications": ["hydraulics_L2"],
    },
    {
        "id": "TECH-009",
        "name": "Marcus Wei",
        "skills": ["power", "rotating_equipment"],
        "available_from": "2026-07-16T08:00:00Z",
        "shift": "day",
        "certifications": ["cat_genset"],
    },
]

SKILL_BY_ASSET: dict[str, str] = {
    "mud_pump": "rotating_equipment",
    "top_drive": "rotating_equipment",
    "solids_control": "solids_control",
    "power": "power",
}

# Sample SVM alerts for /demo
DEMO_ALERTS: list[dict[str, Any]] = [
    {
        "equipment_id": "MP-A-01",
        "anomaly_class": "bearing_pitting",
        "confidence": 0.93,
        "window_start": "2026-07-13T10:00:00Z",
        "window_end": "2026-07-13T10:05:00Z",
    },
    {
        "equipment_id": "MP-B-02",
        "anomaly_class": "shaft_misalignment",
        "confidence": 0.87,
        "window_start": "2026-07-13T11:00:00Z",
        "window_end": "2026-07-13T11:05:00Z",
    },
    {
        "equipment_id": "SHAKER-03",
        "anomaly_class": "cavitation_severe",
        "confidence": 0.90,
        "window_start": "2026-07-13T12:00:00Z",
        "window_end": "2026-07-13T12:05:00Z",
    },
    {
        "equipment_id": "GEN-02",
        "anomaly_class": "minor_imbalance",
        "confidence": 0.71,
        "window_start": "2026-07-13T13:00:00Z",
        "window_end": "2026-07-13T13:05:00Z",
    },
    {
        "equipment_id": "TDS-01",
        "anomaly_class": "bearing_pitting",
        "confidence": 0.94,
        "window_start": "2026-07-13T14:00:00Z",
        "window_end": "2026-07-13T14:05:00Z",
    },
]


def resolve_equipment(equipment_id: str | None) -> tuple[str, dict[str, Any]]:
    eid = equipment_id if equipment_id in EQUIPMENT else "MP-A-01"
    return eid, EQUIPMENT[eid]


def anomaly_for(equipment_id: str | None, hint: str | None = None) -> str:
    if hint and hint in FFT_PROFILES:
        return hint
    _, eq = resolve_equipment(equipment_id)
    return str(eq["default_anomaly"])
