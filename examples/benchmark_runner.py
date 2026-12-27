"""Standalone benchmark aggregation utility for sanitized JSONL run logs.

Reads aggregated run records (no raw docs or prompts), computes mean/std
quality scores, relative cost index against baseline `B0-single-shot`, and
per-phase token shares, and optionally writes a CSV matching
`results/benchmarks.template.csv`.

Run against the synthetic demo fixture:
    python -m examples.benchmark_runner examples/fixtures/synthetic_demo_runs.jsonl
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any


CSV_COLUMNS = [
    "run_group",
    "scenario_category",
    "variant",
    "num_runs",
    "generator_tier",
    "judge_tier",
    "correctness_mean",
    "correctness_std",
    "relevancy_mean",
    "relevancy_std",
    "faithfulness_mean",
    "faithfulness_std",
    "relative_cost_index",
    "avg_latency_sec",
    "completion_rate_pct",
    "notes",
]


def _mean_std(values: list[float]) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    mean = sum(values) / len(values)
    if len(values) < 2:
        return mean, 0.0
    variance = sum((v - mean) ** 2 for v in values) / (len(values) - 1)
    return mean, math.sqrt(variance)


def load_runs(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no} of {path}: {exc}") from exc
    return records


def aggregate_runs(
    records: list[dict[str, Any]],
    baseline_variant: str = "B0-single-shot",
) -> list[dict[str, Any]]:
    """Group records by (scenario_category, variant) and compute summary stats."""
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        key = (rec["scenario_category"], rec["variant"])
        groups[key].append(rec)

    baseline_tokens: dict[str, float] = {}
    for (category, variant), items in groups.items():
        if variant == baseline_variant:
            tokens = [float(r["total_tokens"]) for r in items if r.get("completed", True)]
            if tokens:
                baseline_tokens[category] = sum(tokens) / len(tokens)

    rows: list[dict[str, Any]] = []
    for (category, variant) in sorted(groups.keys()):
        items = groups[(category, variant)]
        completed = [r for r in items if r.get("completed", True)]
        completion_rate = (len(completed) / len(items)) * 100.0 if items else 0.0

        corr_m, corr_s = _mean_std([float(r["correctness"]) for r in completed])
        rel_m, rel_s = _mean_std([float(r["answer_relevancy"]) for r in completed])
        faith_m, faith_s = _mean_std([float(r["faithfulness"]) for r in completed])
        avg_latency = (
            sum(float(r["latency_sec"]) for r in completed) / len(completed)
            if completed
            else 0.0
        )

        avg_tokens = (
            sum(float(r["total_tokens"]) for r in completed) / len(completed)
            if completed
            else 0.0
        )
        base = baseline_tokens.get(category)
        rel_cost = round(avg_tokens / base, 2) if base and avg_tokens > 0 else "N/A"

        gen_tiers = sorted({str(r.get("generator_tier", "unknown")) for r in items})
        judge_tiers = sorted({str(r.get("judge_tier", "unknown")) for r in items})
        is_synthetic = any(r.get("synthetic", False) for r in items)

        rows.append(
            {
                "run_group": f"{category.lower()}_{variant.lower()}",
                "scenario_category": category,
                "variant": variant,
                "num_runs": len(items),
                "generator_tier": "/".join(gen_tiers),
                "judge_tier": "/".join(judge_tiers),
                "correctness_mean": f"{corr_m:.3f}",
                "correctness_std": f"{corr_s:.3f}",
                "relevancy_mean": f"{rel_m:.3f}",
                "relevancy_std": f"{rel_s:.3f}",
                "faithfulness_mean": f"{faith_m:.3f}",
                "faithfulness_std": f"{faith_s:.3f}",
                "relative_cost_index": rel_cost,
                "avg_latency_sec": f"{avg_latency:.1f}",
                "completion_rate_pct": f"{completion_rate:.1f}",
                "notes": "SYNTHETIC DEMO ONLY" if is_synthetic else "",
            }
        )
    return rows


def compute_phase_token_share(records: list[dict[str, Any]]) -> dict[str, float]:
    """Compute average share (%) of total tokens consumed by each pipeline phase."""
    totals: dict[str, float] = defaultdict(float)
    grand_total = 0.0
    for rec in records:
        if not rec.get("completed", True):
            continue
        phase_map = rec.get("phase_tokens") or {}
        for phase, count in phase_map.items():
            val = float(count)
            totals[phase] += val
            grand_total += val
    if grand_total == 0.0:
        return {}
    return {phase: (val / grand_total) * 100.0 for phase, val in sorted(totals.items())}


def write_csv(rows: list[dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate sanitized RippleSim benchmark logs.")
    parser.add_argument("input_jsonl", type=Path, help="Path to sanitized JSONL run log.")
    parser.add_argument(
        "--output-csv",
        type=Path,
        default=None,
        help="Optional output CSV path matching results/benchmarks.template.csv.",
    )
    args = parser.parse_args()

    records = load_runs(args.input_jsonl)
    rows = aggregate_runs(records)

    print(f"Loaded {len(records)} records across {len(rows)} group(s).")
    for row in rows:
        print(
            f"  {row['scenario_category']:10s} | {row['variant']:20s} | "
            f"corr={row['correctness_mean']} rel={row['relevancy_mean']} "
            f"faith={row['faithfulness_mean']} cost={row['relative_cost_index']}x "
            f"done={row['completion_rate_pct']}% {row['notes']}"
        )

    shares = compute_phase_token_share(records)
    if shares:
        print("\nPhase token share:")
        for phase, pct in shares.items():
            print(f"  {phase:22s}: {pct:5.1f}%")

    if args.output_csv:
        write_csv(rows, args.output_csv)
        print(f"\nWrote CSV summary to {args.output_csv}")


if __name__ == "__main__":
    main()
