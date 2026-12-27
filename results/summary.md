# Sanitized Benchmark Results

> **Publication Status — Pending Sanitized Aggregates**  
> This document publishes the reporting structure ahead of approved, anonymized aggregate exports. Cells marked `—` indicate metrics pending publication. **No fabricated, estimated, or proprietary numbers are included.**

For definitions of metrics, scenario categories, and baseline variants, see [../docs/benchmark-methodology.md](../docs/benchmark-methodology.md).

---

## 1. Run Configuration Metadata

| Field | Value |
| :--- | :--- |
| **Evaluation Window** | Pending publication |
| **Generator Model(s)** | Configurable per session (model IDs anonymized) |
| **Judge Model** | OpenAI-compatible judge (tier anonymized) |
| **Runs per Configuration (`N`)** | Pending export (protocol target: `N ≥ 3`) |
| **Sanitization Status** | Aggregated only — no raw docs, prompts, PII, or internal spend |

---

## 2. Quality Scores by Scenario Category

| Category | Variant | `N` | Correctness (0–1) | Answer Relevancy (0–1) | Faithfulness (0–1) | Notes |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `SC-TRADE` | `V2 — Full RippleSim` | — | — | — | — | Pending export |
| `SC-REG` | `V2 — Full RippleSim` | — | — | — | — | Pending export |
| `SC-LAUNCH` | `V2 — Full RippleSim` | — | — | — | — | Pending export |
| `SC-ESG` | `V2 — Full RippleSim` | — | — | — | — | Pending export |

---

## 3. Baseline & Ablation Comparison

| Variant | Correctness (0–1) | Answer Relevancy (0–1) | Faithfulness (0–1) | Relative Cost (`B0 = 1.0×`) | Avg. Latency (s) | Completion Rate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `B0 — Single-Shot LLM` | — | — | — | `1.0×` | — | — |
| `B1 — Standard RAG` | — | — | — | — | — | — |
| `V1 — Single-Platform Sim` | — | — | — | — | — | — |
| `V2 — Full RippleSim` | — | — | — | — | — | — |

---

## 4. Pipeline Cost & Latency Breakdown (Normalized)

| Phase | Share of Total Tokens (%) | Share of Wall-Clock Time (%) | Primary Optimization Lever |
| :--- | :---: | :---: | :--- |
| **01. Graph Build & Deduplication** | — | — | Chunk sizing, alias-merge batching |
| **02. Persona Synthesis** | — | — | Caching grounded profiles per graph |
| **03. Multi-Platform Simulation** | — | — | Tiered model routing, epoch compaction |
| **04. ReACT Report & Evaluation** | — | — | Bounded retrieval calls, judge sampling |

---

## 5. Qualitative Observations & Failure Modes

*(Replace or expand with your sanitized engineering observations before publishing.)*

- **Target strengths to evaluate:** Multi-stakeholder trade-offs surfaced compared to static summaries; traceable citations for analyst auditability.
- **Common failure modes:**
  - Alias fragmentation during entity extraction on acronym-heavy documents.
  - Diminishing diversity in later simulation rounds without shock injection or persona constraints.
  - Sensitivity of reference-based faithfulness scoring when emergent simulation insights extrapolate beyond the initial static source text.
- **Planned next iterations:** Expanded human rubric calibration, smaller-model routing for high-volume simulation turns, and deterministic replay checks.

---

## 6. Exporting Data

Use [benchmarks.template.csv](benchmarks.template.csv) to store sanitized aggregate exports for generating charts or updating the tables above. Keep raw run logs out of version control (`.gitignore` already excludes `*.raw.*`, `*.private.*`, and `raw_data/`).
