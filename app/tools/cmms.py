"""Bogus CMMS REST — parts catalog + technician roster from fixtures."""

from __future__ import annotations

from typing import Any

from app.tools.fixtures import (
    PARTS_CATALOG,
    SKILL_BY_ASSET,
    TECHNICIANS,
    resolve_equipment,
)


def cmms_inventory(part_number: str | None = None, equipment_id: str | None = None) -> dict[str, Any]:
    # ponytail: fixture only; swap for SAP PM / Maximo REST later
    eid, eq = resolve_equipment(equipment_id)

    if part_number and part_number in PARTS_CATALOG:
        keys = [part_number]
    else:
        keys = list(eq["critical_parts"])

    lines = []
    for key in keys:
        part = PARTS_CATALOG.get(key)
        if not part:
            continue
        qty = int(part["quantity_on_hand"])
        lines.append(
            {
                "part_number": key,
                "description": part["description"],
                "quantity_on_hand": qty,
                "warehouse": part["warehouse"],
                "unit_cost_usd": part["unit_cost_usd"],
                "lead_time_days": part.get("lead_time_days", 0 if qty > 0 else 21),
                "in_stock": qty > 0,
            }
        )

    primary = lines[0] if lines else {
        "part_number": part_number or "UNKNOWN",
        "description": "Unknown part",
        "quantity_on_hand": 0,
        "warehouse": "N/A",
        "unit_cost_usd": 0,
        "lead_time_days": 21,
        "in_stock": False,
    }

    return {
        "equipment_id": eid,
        "equipment_name": eq["name"],
        "part_number": primary["part_number"],
        "description": primary["description"],
        "quantity_on_hand": primary["quantity_on_hand"],
        "warehouse": primary["warehouse"],
        "lead_time_days": primary["lead_time_days"],
        "lines": lines,
        "any_stockout": any(not ln["in_stock"] for ln in lines),
        "source": "bogus_cmms_inventory",
    }


def cmms_schedule(equipment_id: str | None = None, skill: str | None = None) -> dict[str, Any]:
    # ponytail: fixture only; swap for SAP PM / Maximo REST later
    eid, eq = resolve_equipment(equipment_id)
    needed = skill or SKILL_BY_ASSET.get(eq["asset_class"], "rotating_equipment")

    matched = [t for t in TECHNICIANS if needed in t["skills"]]
    pool = matched or TECHNICIANS
    # earliest by available_from string (ISO — lexical sort works)
    pool = sorted(pool, key=lambda t: t["available_from"])

    return {
        "equipment_id": eid,
        "equipment_name": eq["name"],
        "skill": needed,
        "technicians": pool,
        "earliest_slot": pool[0]["available_from"] if pool else None,
        "recommended_technician": pool[0]["id"] if pool else None,
        "roster_size": len(TECHNICIANS),
        "source": "bogus_cmms_schedule",
    }
