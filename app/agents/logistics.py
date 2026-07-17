"""Logistics Coordinator — CMMS inventory + schedule (bogus tools)."""

from __future__ import annotations

import json
from typing import Any

from app.llm.groq_client import GroqClient
from app.prompts.system import LOGISTICS_SYSTEM
from app.schemas import SpecialistResult, SvmAlert
from app.tools.cmms import cmms_inventory, cmms_schedule

LOGISTICS_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "cmms_inventory",
            "description": "Check CMMS replacement part inventory",
            "parameters": {
                "type": "object",
                "properties": {
                    "part_number": {"type": "string"},
                    "equipment_id": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cmms_schedule",
            "description": "Check CMMS technician availability",
            "parameters": {
                "type": "object",
                "properties": {
                    "equipment_id": {"type": "string"},
                    "skill": {"type": "string"},
                },
            },
        },
    },
]


def _tool_impls() -> dict[str, Any]:
    return {
        "cmms_inventory": cmms_inventory,
        "cmms_schedule": cmms_schedule,
    }


def _stub_findings(alert: SvmAlert) -> dict[str, Any]:
    inv = cmms_inventory(equipment_id=alert.equipment_id)
    sched = cmms_schedule(equipment_id=alert.equipment_id)
    tech = sched["technicians"][0] if sched["technicians"] else None
    return {
        "parts_available": inv["quantity_on_hand"] > 0,
        "earliest_slot": sched["earliest_slot"],
        "recommended_technician": tech["id"] if tech else None,
        "summary": (
            f"Part {inv['part_number']}: qty {inv['quantity_on_hand']} on hand; "
            f"earliest tech slot {sched['earliest_slot']}."
        ),
        "tools": {"inventory": inv, "schedule": sched},
    }


async def run_logistics_coordinator(alert: SvmAlert, llm: GroqClient | None = None) -> SpecialistResult:
    llm = llm or GroqClient()
    try:
        if llm.available:
            raw = llm.chat(
                system=LOGISTICS_SYSTEM,
                user=json.dumps(alert.model_dump(mode="json")),
                tools=LOGISTICS_TOOLS,
                tool_impls=_tool_impls(),
            )
            try:
                findings = json.loads(raw)
            except json.JSONDecodeError:
                findings = {**_stub_findings(alert), "llm_raw": raw}
        else:
            findings = _stub_findings(alert)
        return SpecialistResult(agent="logistics_coordinator", status="ok", findings=findings)
    except Exception as exc:  # noqa: BLE001
        return SpecialistResult(agent="logistics_coordinator", status="error", error=str(exc))
