"""Post-synthesis guardrails for maintenance directives."""

from __future__ import annotations

from typing import Any, Optional

from app.schemas import (
    CRITICAL_ANOMALY_CLASSES,
    DraftWorkOrder,
    EvidenceItem,
    MaintenanceDirective,
    RecommendedAction,
    SpecialistResult,
    SvmAlert,
)


def _signal_confidence(results: list[SpecialistResult]) -> Optional[float]:
    for r in results:
        if r.agent == "signal_specialist" and r.status == "ok" and r.findings:
            conf = r.findings.get("signal_confidence")
            if isinstance(conf, (int, float)):
                return float(conf)
    return None


def apply_guardrails(
    directive: MaintenanceDirective,
    alert: SvmAlert,
    results: list[SpecialistResult],
) -> MaintenanceDirective:
    flags: list[str] = list(directive.guardrail_flags)

    # Never fabricate: strip evidence from timed-out/errored agents that LLM invented
    failed = {r.agent for r in results if r.status in ("timeout", "error")}
    if failed:
        cleaned = [e for e in directive.evidence if e.source not in failed]
        if len(cleaned) != len(directive.evidence):
            flags.append("stripped_evidence_from_failed_specialists")
            directive = directive.model_copy(update={"evidence": cleaned})

    # IMMEDIATE_SHUTDOWN requires signal confidence > 0.85 AND critical class
    if directive.recommended_action == RecommendedAction.IMMEDIATE_SHUTDOWN:
        sig_conf = _signal_confidence(results)
        critical = alert.anomaly_class in CRITICAL_ANOMALY_CLASSES
        ok = sig_conf is not None and sig_conf > 0.85 and critical
        if not ok:
            flags.append(
                "coerced_immediate_shutdown_to_schedule_maintenance"
                f"(signal_confidence={sig_conf}, critical_class={critical})"
            )
            directive = directive.model_copy(
                update={"recommended_action": RecommendedAction.SCHEDULE_MAINTENANCE}
            )

    # Draft work orders are never auto-approved
    if directive.draft_work_order is not None and directive.draft_work_order.auto_approved:
        flags.append("forced_draft_work_order_auto_approved_false")
        directive = directive.model_copy(
            update={
                "draft_work_order": directive.draft_work_order.model_copy(
                    update={"auto_approved": False}
                )
            }
        )

    if flags:
        directive = directive.model_copy(update={"guardrail_flags": flags})
    return directive


def stub_synthesize(alert: SvmAlert, results: list[SpecialistResult]) -> MaintenanceDirective:
    """Deterministic synthesis when Groq is unavailable (foo-bar path)."""
    evidence: list[EvidenceItem] = []
    disagreements: list[str] = []
    signal_conf: Optional[float] = None
    matched: str = alert.anomaly_class

    for r in results:
        if r.status != "ok" or not r.findings:
            disagreements.append(f"{r.agent}: {r.status}" + (f" ({r.error})" if r.error else ""))
            continue
        summary = str(r.findings.get("summary") or r.findings)
        conf = r.findings.get("signal_confidence")
        if r.agent == "signal_specialist":
            signal_conf = float(conf) if isinstance(conf, (int, float)) else None
            matched = str(r.findings.get("matched_defect") or matched)
        evidence.append(
            EvidenceItem(
                source=r.agent,
                summary=summary,
                confidence=float(conf) if isinstance(conf, (int, float)) else None,
                raw=r.findings,
            )
        )

    critical = alert.anomaly_class in CRITICAL_ANOMALY_CLASSES
    if signal_conf is not None and signal_conf > 0.85 and critical:
        action = RecommendedAction.IMMEDIATE_SHUTDOWN
        confirmed = True
        confidence = signal_conf
    elif signal_conf is not None and signal_conf >= 0.6:
        action = RecommendedAction.SCHEDULE_MAINTENANCE
        confirmed = True
        confidence = signal_conf
    else:
        action = RecommendedAction.MONITOR
        confirmed = False
        confidence = signal_conf if signal_conf is not None else alert.confidence

    draft = None
    if action != RecommendedAction.MONITOR:
        draft = DraftWorkOrder(
            title=f"Inspect/replace bearing on {alert.equipment_id}",
            priority="critical" if action == RecommendedAction.IMMEDIATE_SHUTDOWN else "high",
            parts=["SKF-6322"],
            notes="Draft only — human confirmation required before CMMS submit.",
            auto_approved=False,
        )

    return MaintenanceDirective(
        failure_mode=matched,
        confirmed=confirmed,
        confidence=confidence,
        evidence=evidence,
        recommended_action=action,
        disagreements=disagreements,
        draft_work_order=draft,
    )


def parse_directive_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        # drop first fence and optional trailing fence
        lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    import json

    return json.loads(text)
