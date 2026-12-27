# Benchmark Methodology

This document defines the evaluation protocol used to assess RippleSim's **output quality**, **grounding**, **cost efficiency**, and **operational stability** across sanitized scenario categories.

---

## 1. Evaluation Objectives

1. Measure whether multi-agent simulation reports remain **factually faithful** to source inputs and simulated events.
2. Quantify **relevance and completeness** relative to the scenario scope prompt.
3. Understand **cost and latency distribution** across pipeline phases and model choices.
4. Compare the full pipeline against simpler **baseline architectures** (ablation study).

---

## 2. Sanitized Scenario Categories

To avoid sharing proprietary documents or client prompts, benchmark runs are grouped into generalized scenario archetypes:

| Category ID | Archetype | Key Characteristics |
| :--- | :--- | :--- |
| `SC-TRADE` | Cross-border trade & tariffs | Multi-country policy friction, supply-chain dependencies, retaliatory cycles |
| `SC-REG` | Regional regulatory dynamics | Overlapping mandates, compliance trade-offs, institutional negotiation |
| `SC-LAUNCH` | Global product launch strategy | Consumer sentiment shifts, competitive responses, channel adoption |
| `SC-ESG` | Energy / ESG compliance crisis | Investor pressure, litigation risk, reputational & governance trade-offs |

*Each benchmark entry records only the category ID, sanitized configuration metadata, and aggregated metrics—never raw input texts, entity PII, or verbatim prompts.*

---

## 3. Quality Metrics (Automated Evaluation)

Automated scoring uses [DeepEval](https://github.com/confident-ai/deepeval) with an OpenAI-compatible judge model over `(input, actual_output, expected_output, retrieval_context)`:

| Metric | Implementation | What It Measures | Scale |
| :--- | :--- | :--- | :--- |
| **Correctness** | `GEval` custom rubric | Checks whether facts in `actual_output` contradict reference context; heavily penalizes omission of key details while tolerating phrasing/opinion variance | `0.0 – 1.0` |
| **Answer Relevancy** | `AnswerRelevancyMetric` | Measures how directly the synthesized report addresses the scenario prompt without off-topic drift | `0.0 – 1.0` |
| **Faithfulness** | `FaithfulnessMetric` | Detects unsupported claims (hallucinations) relative to retrieved graph/simulation context | `0.0 – 1.0` |

### Rubric Principles for `Correctness`
- Verify factual alignment against the reference context.
- Penalize material omissions of critical stakeholders, constraints, or causal links.
- Allow reasonable variance in wording and analytical framing.

---

## 4. Operational & Efficiency Metrics

Captured via per-phase telemetry (`operation_name`, `model`, `provider`, `input_tokens`, `output_tokens`):

| Metric | Definition | Why It Matters |
| :--- | :--- | :--- |
| **Phase Token Share (%)** | `(phase_tokens / total_run_tokens) × 100` | Identifies optimization targets (e.g., compacting simulation prompts vs. report synthesis) |
| **Total Tokens per Run** | Sum of input + output tokens across Phases 01–04 | Tracks cost scaling across document size, agent count, and round count |
| **Relative Cost Index** | Normalized cost vs. baseline run (`baseline = 1.0×`) | Enables safe public comparison without exposing vendor contracts or internal spend |
| **Phase Wall-Clock Latency (s)** | Elapsed time per pipeline phase | Highlights bottlenecks (extraction, simulation bursts, report generation) |
| **Completion Rate (%)** | Successful end-to-end runs / total attempted runs | Captures timeout, rate-limit, and orchestration reliability |

---

## 5. Baseline & Ablation Design

To isolate where value (and cost) comes from, evaluate variants on the same scenario category and token budget ceiling:

| Variant | Description | Question Answered |
| :--- | :--- | :--- |
| `B0 — Single-Shot LLM` | Direct summary/forecast prompt over the source document | Does the pipeline beat naive prompting? |
| `B1 — Standard RAG` | Vector retrieval + structured report prompt (no agent simulation) | What does dynamic multi-agent interaction add over static retrieval? |
| `V1 — Single-Platform Sim` | Persona synthesis + one social feed + ReACT report | Does multi-platform separation meaningfully change emergent stances? |
| `V2 — Full RippleSim` | Multi-platform sim + temporal branching/shocks + ReACT report | Full quality vs. latency/cost trade-off |

---

## 6. Controls, Variance & Bias Mitigation

- **Generator vs. Judge Separation:** Record both the generator model family and judge model family; ideally avoid using the exact same model checkpoint for both generation and judging in formal ablations.
- **Multi-Run Sampling:** Multi-agent simulations are stochastic; report **mean and range (or std. dev.)** across `N ≥ 3` runs per configuration when compute allows.
- **Fixed Evaluation Context:** Hold the `retrieval_context` / reference rubric constant across variants so scores are directly comparable.
- **Human Spot-Check Calibration:** Periodically audit a stratified sample of low- and high-scoring reports to catch judge blind spots (e.g., rewarding verbosity or penalizing valid second-order hypotheses not explicit in static source text).
- **Sanitization Gate:** Before exporting results to `results/`, strip any client names, raw excerpts, prompt strings, internal IDs, or exact dollar spend if confidential.

---

## 7. Known Limitations

- **Simulation fidelity vs. real-world ground truth:** Agent outputs model plausible stakeholder dynamics, not guaranteed forecasts.
- **Judge model sensitivity:** `GEval`, `AnswerRelevancyMetric`, and `FaithfulnessMetric` depend on the judge model's reasoning quality and rubric framing.
- **Second-order hypothesis penalty:** Reference-based `Faithfulness` can under-score legitimate emergent simulation findings if the evaluation context only includes the initial static document instead of grounded simulation event logs.
- **Context compaction trade-offs:** Epoch summarization improves tractability on long horizons but may compress minority dissenting views.
