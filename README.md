# RippleSim — Agent-Based Scenario Simulation Case Study

> **Sanitized Public Case Study**  
> This repository documents the system architecture, evaluation methodology, and sanitized findings template for **RippleSim**, an agent-based simulation and scenario intelligence platform developed during an internship.  
> **No proprietary source code, internal prompts, credentials, client documents, or raw scenario datasets are included.**

---

## Table of Contents

- [Problem Statement](#problem-statement)
- [System Overview](#system-overview)
- [Architecture Diagram](#architecture-diagram)
- [Key Technical Highlights](#key-technical-highlights)
- [Benchmark Methodology](#benchmark-methodology)
- [Results Summary](#results-summary)
- [Repository Contents](#repository-contents)
- [Reference Code & Quick Verification](#reference-code--quick-verification)
- [Tech Stack](#tech-stack)
- [Engineering Takeaways](#engineering-takeaways)
- [Confidentiality & Attribution](#confidentiality--attribution)

---

## Problem Statement

Conventional document analysis and LLM workflows struggle with complex multi-stakeholder scenarios:

- **Static summaries miss ripple effects:** One-shot LLM summaries describe what a document says, not how competing actors, regulators, and markets react and retaliate over time.
- **Standard RAG lacks behavioral state:** Retrieval over static text chunks cannot model evolving incentives, shifting alliances, or episodic memory across decision rounds.
- **Unverified forecasts are hard to trust:** Black-box outputs without traceable evidence or interactive stress-testing are difficult for decision-makers to audit.

RippleSim addresses these gaps by turning unstructured source documents into a structured knowledge graph, synthesizing grounded stakeholder personas, simulating emergent interactions across multiple social environments, generating citation-backed reports, and allowing direct agent interrogation.

---

## System Overview

The platform is organized as a **5-phase observable pipeline**:

1. **Knowledge Graph Build:** Parses source documents (PDF, Markdown, TXT), extracts a scenario-specific ontology, deduplicates entity aliases, and stores relationships in persistent graph memory.
2. **Environment Setup & Persona Synthesis:** Converts graph entities (plus optional user-injected stakeholders) into grounded agent profiles with goals, constraints, stances, and communication styles.
3. **Multi-Platform Simulation & Temporal Branching:** Runs bounded micro-bursts of agent interactions across three distinct platform dynamics (microblogging feed, threaded forum, and professional network) with exogenous shock injection, epoch summarization, and scenario branching.
4. **Sourced Intelligence Briefing & Evaluation:** Uses a ReACT synthesis agent to gather evidence from graph memory, simulation logs, and optional live news, drafts structured reports with traceable citations, and evaluates quality via automated metrics.
5. **Interactive Agent Interrogation:** Supports 1-on-1 interviews and multi-agent batch surveys so analysts can probe reasoning, test hypothetical interventions, and surface disagreements.

---

## Architecture Diagram

```mermaid
flowchart TB
    subgraph P1 ["01. Ingestion & Knowledge Graph Build"]
        DOC["Source Documents (PDF / MD / TXT)"] --> PARSE["Document Parsing & OCR"]
        PARSE --> ONTO["Ontology Schema Extraction"]
        ONTO --> DEDUP["Entity & Alias Deduplication"]
        DEDUP --> GRAPH["Persistent Graph Memory"]
    end

    subgraph P2 ["02. Workbench & Persona Synthesis"]
        GRAPH --> VIS["Interactive 2D / 3D Graph View"]
        VIS --> INJECT["Custom Stakeholder Injection"]
        INJECT --> PERSONA["Grounded Persona Synthesis"]
        PERSONA --> CFG["World & Platform Configuration"]
    end

    subgraph P3 ["03. Multi-Platform Simulation & Branching"]
        CFG --> DIR["Temporal Orchestrator (Chronos-style)"]
        DIR --> PLAZA["Microblog Feed (Fast-moving)"]
        DIR --> FORUM["Threaded Forum (Long-form debate)"]
        DIR --> NET["Professional Network (Formal stances)"]
        DIR --> SHOCK["Shock Injection & Branching Tree"]
        SHOCK --> MEM["Epoch Summaries & Memory Updates"]
        MEM --> DIR
    end

    subgraph P4 ["04. Report Synthesis & Evaluation"]
        PLAZA & FORUM & NET --> LOGS["Simulation Event Logs"]
        LOGS --> REACT["ReACT Synthesis Agent"]
        GRAPH --> REACT
        NEWS["Optional Live Context Feed"] --> REACT
        REACT --> EVAL["Automated Evaluation (DeepEval)"]
        EVAL --> REPORT["Citation-Backed Report"]
    end

    subgraph P5 ["05. Interactive Interrogation"]
        REPORT --> INTERVIEW["Interrogation Console"]
        INTERVIEW --> ONE["1-on-1 Entity Uplink"]
        INTERVIEW --> BATCH["Multi-Agent Batch Survey"]
    end
```

For the detailed component breakdown, execution flow, and design trade-offs, see [docs/architecture.md](docs/architecture.md).

---

## Key Technical Highlights

- **Asynchronous Multi-Phase Orchestration:** Long-running graph builds, simulations, and report generation execute asynchronously with polling/SSE telemetry and safe stop/resume checkpoints.
- **Multi-Platform Social Dynamics:** Separating viral short-form feeds, long-form debate threads, and formal institutional networks captures different stakeholder signaling behaviors.
- **Branch-Aware Temporal Control:** Bounded micro-bursts, shock injection, and epoch compaction keep long-horizon runs tractable while tracking alternative scenario branches.
- **Automated Quality & Cost Observability:** Built-in LLM-as-a-judge checks (correctness, relevancy, faithfulness) paired with per-phase token and cost tracking.
- **Provider-Agnostic Inference:** Supports swapping LLM endpoints per session for cost/quality benchmarking and evaluation isolation.

---

## Benchmark Methodology

Evaluation covers both **output quality** and **operational efficiency** across sanitized scenario categories (without publishing raw source documents or prompts):

- **Quality Metrics (DeepEval / LLM-as-a-Judge):**
  - *Correctness* — GEval rubric checking factual consistency and omissions against expected context.
  - *Answer Relevancy* — Alignment between the scenario prompt and synthesized report.
  - *Faithfulness* — Hallucination check against retrieved graph and simulation context.
- **Efficiency Metrics:** Per-phase token consumption, normalized cost share, wall-clock latency, and run stability.
- **Recommended Baselines:** Single-shot LLM summary, standard RAG report, and single-platform simulation vs. full multi-platform branching.

See [docs/benchmark-methodology.md](docs/benchmark-methodology.md) for the full protocol, rubric details, and known limitations.

---

## Results Summary

Aggregated, sanitized metrics and qualitative engineering observations are tracked in [results/summary.md](results/summary.md) with a matching CSV schema in [results/benchmarks.template.csv](results/benchmarks.template.csv).

> **Note:** Quantitative results are currently pending publication of sanitized, approved benchmark aggregates (unpopulated cells are marked `—`). No fabricated or proprietary numbers are published.

---

## Repository Contents

```text
ripplesim/
├── .gitignore
├── README.md
├── docs/
│   ├── architecture.md              # Detailed system architecture & trade-offs
│   └── benchmark-methodology.md     # Evaluation metrics, baselines & limitations
├── examples/                        # Original, self-contained reference code (no proprietary code)
│   ├── schemas.py                   # Typed dataclasses for the 5-phase pipeline contracts
│   ├── branch_tree_demo.py          # Standalone branch-tree & epoch compaction demo
│   ├── benchmark_runner.py          # JSONL -> sanitized CSV & phase token-share aggregator
│   ├── deepeval_harness_example.py  # Minimal public DeepEval metric wiring example
│   └── fixtures/
│       └── synthetic_demo_runs.jsonl# Clearly labeled synthetic fixture (NOT real results)
├── tests/
│   └── test_examples.py             # Runnable unittest suite verifying the reference modules
└── results/
    ├── summary.md                   # Sanitized results & qualitative findings template
    └── benchmarks.template.csv      # Schema for aggregated benchmark exports
```

---

## Reference Code & Quick Verification

The `examples/` and `tests/` directories provide **original, simplified reference implementations** illustrating the data contracts, branching state model, and benchmark aggregation pipeline described in this case study. They are written from scratch for demonstration and contain **no proprietary internship code**.

With Python 3.10+ (standard library only — no external packages required for the core demos and tests):

```bash
# Run the unit test suite
python -m unittest discover -s tests -v

# Run the standalone branching & epoch compaction demo
python -m examples.branch_tree_demo

# Run the benchmark aggregator against the synthetic demo fixture
python -m examples.benchmark_runner examples/fixtures/synthetic_demo_runs.jsonl
```

> **Note:** `examples/fixtures/synthetic_demo_runs.jsonl` is strictly **synthetic demo data** used to verify the aggregator script — do not cite its numbers as measured benchmark results.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend & Orchestration** | Python 3.11/3.12, Flask, Flask-CORS, Async task management |
| **Agent Simulation** | CAMEL-OASIS, CAMEL-AI, custom branch-aware temporal orchestrator |
| **Memory & Retrieval** | Graph memory engine (Zep Cloud), vector search (Pinecone), embeddings |
| **Document Ingestion** | PyMuPDF, OCR pipeline (Mistral OCR), encoding normalization |
| **Evaluation & Telemetry** | DeepEval (`GEval`, `AnswerRelevancyMetric`, `FaithfulnessMetric`), per-phase token/cost tracking |
| **Persistence & Auth** | Supabase (PostgreSQL, Auth, Storage) |
| **Frontend** | Vue 3, Vite, Vue Router, D3.js, Three.js, Axios, SSE, Vue-i18n |

---

## Engineering Takeaways

- **Entity deduplication quality compounds downstream:** Alias merges missed in Phase 01 fragment agent memory and split stakeholder stances across Phases 03–05.
- **Bounded micro-bursts beat unbounded loops:** Compacting simulation activity into epoch summaries reduces context bloat and makes branching runs easier to inspect and resume.
- **Cost concentrates unevenly across phases:** Tracking tokens per phase and model makes it possible to reserve stronger models for ontology, persona, and report synthesis while using lighter models for high-volume simulation turns.
- **Automated judges need calibration:** LLM-as-a-judge metrics are useful for regression screening, but faithfulness and omission penalties should be paired with periodic human review.

---

## Confidentiality & Attribution

- This repository is an educational/portfolio **architectural case study** containing no proprietary code, private datasets, API keys, or internal deployment details.
- Some components in the underlying platform were built on top of open-source frameworks and libraries (including CAMEL-OASIS/CAMEL-AI, DeepEval, Vue 3, D3.js, and Three.js); those remain subject to their respective licenses.
- All scenario descriptions and result schemas are generalized to avoid exposing confidential or client-specific information.
