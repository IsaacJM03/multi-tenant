"""Supervisor Agent — parallel specialist dispatch + synthesis."""

from __future__ import annotations

import asyncio
import json
from typing import Awaitable, Callable, Literal

from app.agents.guardrails import apply_guardrails, parse_directive_json, stub_synthesize
from app.agents.historian import run_historian_miner
from app.agents.logistics import run_logistics_coordinator
from app.agents.signal import run_signal_specialist
from app.config import settings
from app.llm.groq_client import GroqClient
from app.prompts.system import SUPERVISOR_SYSTEM
from app.schemas import MaintenanceDirective, SpecialistResult, SvmAlert

AgentName = Literal["signal_specialist", "historian_miner", "logistics_coordinator"]


async def _run_with_timeout(
    name: AgentName,
    coro_factory: Callable[[], Awaitable[SpecialistResult]],
    timeout: float,
) -> SpecialistResult:
    try:
        return await asyncio.wait_for(coro_factory(), timeout=timeout)
    except asyncio.TimeoutError:
        return SpecialistResult(
            agent=name,
            status="timeout",
            error=f"timed out after {timeout}s",
        )


async def run_supervisor(alert: SvmAlert, llm: GroqClient | None = None) -> MaintenanceDirective:
    """Hardcoded parallel dispatch of three specialists, then synthesize."""
    llm = llm or GroqClient()
    timeout = settings.specialist_timeout_seconds

    signal_task = _run_with_timeout(
        "signal_specialist",
        lambda: run_signal_specialist(alert, llm),
        timeout,
    )
    historian_task = _run_with_timeout(
        "historian_miner",
        lambda: run_historian_miner(alert, llm),
        timeout,
    )
    logistics_task = _run_with_timeout(
        "logistics_coordinator",
        lambda: run_logistics_coordinator(alert, llm),
        timeout,
    )

    results = list(await asyncio.gather(signal_task, historian_task, logistics_task))

    if llm.available:
        user_payload = {
            "alert": alert.model_dump(mode="json"),
            "specialists": [r.model_dump(mode="json") for r in results],
        }
        raw = llm.chat(
            system=SUPERVISOR_SYSTEM,
            user=json.dumps(user_payload),
        )
        try:
            data = parse_directive_json(raw)
            directive = MaintenanceDirective.model_validate(data)
        except Exception:  # noqa: BLE001 — fall back to deterministic synthesis
            directive = stub_synthesize(alert, results)
            directive = directive.model_copy(
                update={
                    "guardrail_flags": [
                        *directive.guardrail_flags,
                        "llm_synthesis_parse_failed_used_stub",
                    ]
                }
            )
    else:
        directive = stub_synthesize(alert, results)

    return apply_guardrails(directive, alert, results)
