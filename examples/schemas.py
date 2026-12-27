"""Data contract schemas for the RippleSim conceptual 5-phase pipeline.

These dataclasses are original, simplified reference definitions created for
this public case study. They contain no proprietary production code.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


PlatformType = Literal["microblog", "forum", "professional"]
ScenarioCategory = Literal["SC-TRADE", "SC-REG", "SC-LAUNCH", "SC-ESG"]


@dataclass(frozen=True)
class Entity:
    """Normalized stakeholder entity extracted during Phase 01."""

    entity_id: str
    canonical_name: str
    entity_type: str
    aliases: tuple[str, ...] = ()
    summary: str = ""


@dataclass(frozen=True)
class Relationship:
    """Typed directed edge connecting two entities in graph memory."""

    source_id: str
    target_id: str
    relation_type: str
    weight: float = 1.0


@dataclass(frozen=True)
class AgentPersona:
    """Grounded behavioral profile synthesized during Phase 02."""

    agent_id: str
    entity_id: str
    role: str
    objectives: tuple[str, ...]
    constraints: tuple[str, ...]
    risk_appetite: float  # 0.0 (conservative) to 1.0 (aggressive)
    communication_style: str


@dataclass(frozen=True)
class SimulationEvent:
    """Single logged agent action produced during a Phase 03 micro-burst."""

    event_id: str
    branch_id: str
    epoch: int
    platform: PlatformType
    agent_id: str
    action: str
    content: str


@dataclass
class BranchNode:
    """Node in the scenario branching state tree managed in Phase 03."""

    branch_id: str
    parent_id: str | None
    label: str
    shock_summary: str | None = None
    prior_weight: float = 1.0
    posterior_weight: float = 1.0
    epoch_summaries: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class EvaluationScores:
    """Quality metrics returned by the Phase 04 automated evaluator."""

    correctness: float
    answer_relevancy: float
    faithfulness: float

    def validate(self) -> None:
        for name, value in (
            ("correctness", self.correctness),
            ("answer_relevancy", self.answer_relevancy),
            ("faithfulness", self.faithfulness),
        ):
            if not (0.0 <= value <= 1.0):
                raise ValueError(f"{name} must be in [0.0, 1.0], got {value}")


@dataclass(frozen=True)
class PhaseTelemetry:
    """Aggregated token and latency telemetry for a single pipeline phase."""

    phase: str
    input_tokens: int
    output_tokens: int
    latency_sec: float

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens
