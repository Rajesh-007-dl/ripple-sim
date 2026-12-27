"""Unit tests for the RippleSim public case-study reference modules."""

from __future__ import annotations

import math
import unittest
from pathlib import Path

from examples.benchmark_runner import aggregate_runs, compute_phase_token_share, load_runs
from examples.branch_tree_demo import compact_epoch, fork_branch, normalize_branch_weights
from examples.schemas import BranchNode, EvaluationScores, SimulationEvent


FIXTURE_PATH = Path(__file__).resolve().parent.parent / "examples" / "fixtures" / "synthetic_demo_runs.jsonl"


class TestReferenceModules(unittest.TestCase):
    def test_evaluation_scores_validation(self) -> None:
        EvaluationScores(correctness=0.8, answer_relevancy=0.9, faithfulness=0.7).validate()
        with self.assertRaises(ValueError):
            EvaluationScores(correctness=1.2, answer_relevancy=0.5, faithfulness=0.5).validate()

    def test_branch_fork_and_normalization(self) -> None:
        root = BranchNode(branch_id="root", parent_id=None, label="Base")
        child = fork_branch(root, "b1", "Shock", "Delay event", prior_share=0.4)
        self.assertAlmostEqual(root.prior_weight + child.prior_weight, 1.0, places=6)

        posteriors = normalize_branch_weights([root, child], {"root": 0.0, "b1": 0.0})
        self.assertAlmostEqual(sum(posteriors.values()), 1.0, places=6)
        self.assertAlmostEqual(posteriors["root"], 0.6, places=6)
        self.assertAlmostEqual(posteriors["b1"], 0.4, places=6)

    def test_compact_epoch_counts_events(self) -> None:
        events = [
            SimulationEvent("e1", "root", 1, "microblog", "a1", "post", "hi"),
            SimulationEvent("e2", "root", 1, "forum", "a2", "reply", "yo"),
            SimulationEvent("e3", "root", 2, "forum", "a2", "reply", "later"),
        ]
        summary = compact_epoch(1, events)
        self.assertIn("2 events across 2 active agents", summary)
        self.assertIn("forum=1, microblog=1", summary)

    def test_benchmark_runner_aggregates_synthetic_fixture(self) -> None:
        records = load_runs(FIXTURE_PATH)
        rows = aggregate_runs(records)
        self.assertEqual(len(rows), 2)

        by_variant = {row["variant"]: row for row in rows}
        self.assertEqual(by_variant["B0-single-shot"]["relative_cost_index"], 1.0)
        self.assertEqual(by_variant["V2-full-ripplesim"]["num_runs"], 3)
        self.assertEqual(by_variant["V2-full-ripplesim"]["completion_rate_pct"], "66.7")
        self.assertIn("SYNTHETIC DEMO ONLY", by_variant["V2-full-ripplesim"]["notes"])

        shares = compute_phase_token_share(records)
        self.assertTrue(math.isclose(sum(shares.values()), 100.0, rel_tol=1e-4))


if __name__ == "__main__":
    unittest.main()
