"""Shared data types for the multi-agent system."""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class AgentResult:
    agent: str
    status: str  # "ok", "junk", or "error"
    output: Any = None
    notes: str = ""
    duration_ms: float = 0.0


@dataclass
class TraceStep:
    agent: str
    job: str
    input_summary: str
    output_summary: str
    status: str
    notes: str = ""


@dataclass
class RunOutcome:
    report: str
    trace: List[TraceStep] = field(default_factory=list)
    flags: List[str] = field(default_factory=list)
    facts: Dict[str, Any] = field(default_factory=dict)
    plan: List[str] = field(default_factory=list)
    validation: Dict[str, Any] = field(default_factory=dict)
