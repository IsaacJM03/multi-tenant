from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class RecommendedAction(str, Enum):
    MONITOR = "MONITOR"
    SCHEDULE_MAINTENANCE = "SCHEDULE_MAINTENANCE"
    IMMEDIATE_SHUTDOWN = "IMMEDIATE_SHUTDOWN"


CRITICAL_ANOMALY_CLASSES = frozenset(
    {
        "bearing_pitting",
        "shaft_misalignment",
        "cavitation_severe",
    }
)


class SvmAlert(BaseModel):
    """Payload from the ML trigger layer (SVM webhook)."""

    equipment_id: str
    anomaly_class: str
    confidence: float = Field(ge=0.0, le=1.0)
    window_start: datetime
    window_end: datetime


class EvidenceItem(BaseModel):
    source: Literal["signal_specialist", "historian_miner", "logistics_coordinator"]
    summary: str
    confidence: Optional[float] = None
    raw: Optional[dict[str, Any]] = None


class DraftWorkOrder(BaseModel):
    title: str
    priority: Literal["low", "medium", "high", "critical"]
    parts: list[str] = Field(default_factory=list)
    notes: str = ""
    auto_approved: Literal[False] = False


class MaintenanceDirective(BaseModel):
    failure_mode: str
    confirmed: bool
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    recommended_action: RecommendedAction
    disagreements: list[str] = Field(default_factory=list)
    draft_work_order: Optional[DraftWorkOrder] = None
    guardrail_flags: list[str] = Field(default_factory=list)


class SpecialistResult(BaseModel):
    agent: Literal["signal_specialist", "historian_miner", "logistics_coordinator"]
    status: Literal["ok", "timeout", "error"]
    findings: Optional[dict[str, Any]] = None
    error: Optional[str] = None
