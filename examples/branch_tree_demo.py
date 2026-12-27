"""Minimal, standalone demo of branch-aware state tracking and epoch compaction.

Illustrates the conceptual Phase 03 orchestration pattern described in
docs/architecture.md using standard textbook likelihood normalization.
This is an original educational example — not proprietary production code.
"""

from __future__ import annotations

import math
from typing import Iterable

from examples.schemas import BranchNode, SimulationEvent


def normalize_branch_weights(
    branches: list[BranchNode],
    log_likelihoods: dict[str, float],
) -> dict[str, float]:
    """Compute numerically stable posterior weights across active branches."""
    if not branches:
        return {}

    raw_scores: dict[str, float] = {}
    for branch in branches:
        prior = max(branch.prior_weight, 1e-12)
        ll = log_likelihoods.get(branch.branch_id, 0.0)
        raw_scores[branch.branch_id] = math.log(prior) + ll

    max_score = max(raw_scores.values())
    exp_scores = {k: math.exp(v - max_score) for k, v in raw_scores.items()}
    total = sum(exp_scores.values())

    posteriors = {k: v / total for k, v in exp_scores.items()}
    for branch in branches:
        branch.posterior_weight = posteriors[branch.branch_id]
    return posteriors


def fork_branch(
    parent: BranchNode,
    new_branch_id: str,
    label: str,
    shock_summary: str,
    prior_share: float = 0.5,
) -> BranchNode:
    """Create a child branch seeded with the parent's compacted history."""
    if not (0.0 < prior_share < 1.0):
        raise ValueError(f"prior_share must be strictly between 0 and 1, got {prior_share}")

    child_prior = parent.prior_weight * prior_share
    parent.prior_weight = parent.prior_weight * (1.0 - prior_share)

    return BranchNode(
        branch_id=new_branch_id,
        parent_id=parent.branch_id,
        label=label,
        shock_summary=shock_summary,
        prior_weight=child_prior,
        posterior_weight=child_prior,
        epoch_summaries=list(parent.epoch_summaries),
    )


def compact_epoch(epoch: int, events: Iterable[SimulationEvent]) -> str:
    """Summarize raw micro-burst events into a bounded epoch digest."""
    by_platform: dict[str, int] = {}
    actors: set[str] = set()
    total = 0

    for event in events:
        if event.epoch != epoch:
            continue
        total += 1
        by_platform[event.platform] = by_platform.get(event.platform, 0) + 1
        actors.add(event.agent_id)

    if total == 0:
        return f"Epoch {epoch}: no activity recorded."

    breakdown = ", ".join(f"{plat}={count}" for plat, count in sorted(by_platform.items()))
    return (
        f"Epoch {epoch}: {total} events across {len(actors)} active agents ({breakdown})."
    )


def main() -> None:
    root = BranchNode(branch_id="root", parent_id=None, label="Baseline trajectory")
    sample_events = [
        SimulationEvent("e1", "root", 1, "microblog", "agent_a", "post", "Signals concern."),
        SimulationEvent("e2", "root", 1, "forum", "agent_b", "reply", "Counters with cost data."),
        SimulationEvent("e3", "root", 1, "professional", "agent_c", "statement", "Calls for review."),
    ]
    root.epoch_summaries.append(compact_epoch(1, sample_events))

    shocked = fork_branch(
        root,
        new_branch_id="b1_shock",
        label="Regulatory shock branch",
        shock_summary="Hypothetical compliance delay introduced.",
        prior_share=0.4,
    )
    posteriors = normalize_branch_weights(
        [root, shocked],
        log_likelihoods={"root": -0.2, "b1_shock": 0.1},
    )

    for branch in (root, shocked):
        print(
            f"{branch.branch_id:10s} | posterior={posteriors[branch.branch_id]:.3f} "
            f"| summaries={branch.epoch_summaries}"
        )


if __name__ == "__main__":
    main()
