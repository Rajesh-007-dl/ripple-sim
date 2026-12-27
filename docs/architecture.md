# Architecture Deep Dive

This document expands on the high-level diagram in [README.md](../README.md) with conceptual details of each pipeline stage, asynchronous execution flow, and key engineering trade-offs. No proprietary implementation code is included.

---

## 1. End-to-End Execution Flow

Because graph construction, multi-agent simulation, and report synthesis are long-running LLM workflows, the backend decouples request submission from execution and streams progress back to the client.

```mermaid
sequenceDiagram
    actor User
    participant UI as Web Workbench (Vue 3)
    participant API as Orchestration API (Flask)
    participant Graph as Graph Memory Engine
    participant Sim as Simulation Runner (OASIS / Temporal Dir.)
    participant Eval as ReACT Report & Evaluator
    participant Store as Persistence & Telemetry

    User->>UI: Upload document & scenario scope
    UI->>API: Submit ontology & graph build job
    API->>Graph: Parse, extract entities, deduplicate, persist
    API-->>UI: Task status & node/edge counts (polling/SSE)

    User->>UI: Configure stakeholders & run params
    UI->>API: Create & prepare simulation
    API->>Store: Save personas & world config

    User->>UI: Start simulation
    API->>Sim: Execute bounded micro-bursts across platforms
    Sim->>Store: Log events, branch states, epoch summaries, token usage
    API-->>UI: Live status & activity feed (stop/resume supported)

    User->>UI: Generate briefing (with evaluation toggle)
    API->>Eval: Run ReACT evidence gathering & section drafting
    Eval->>Graph: Query entity relationships & memory
    Eval->>Store: Retrieve logs, score via DeepEval, persist report
    UI-->>User: Render sourced briefing & quality scores

    User->>UI: Interrogate single agent or batch survey
    API->>Sim: Query agent persona + episodic memory
    UI-->>User: Return in-character rationale
```

---

## 2. Pipeline Components

### Phase 01 — Ingestion & Knowledge Graph Build
- **Document Parsing:** Normalizes character encodings and extracts structured text from PDF, Markdown, XML, and plain text sources, with OCR fallback for layout-heavy documents.
- **Ontology Extraction:** Infers a scenario-specific schema of entity types and relationship types guided by the user's simulation scope rather than a rigid one-size-fits-all schema.
- **Entity & Alias Deduplication:** Normalizes naming variants (acronyms, short forms, formal legal names) so references to the same real-world actor converge onto a single node.
- **Graph Persistence:** Stores entities, attributes, and typed relationships for both interactive 2D/3D inspection and downstream retrieval.
- **User Controls:** Analysts can inject external stakeholders missing from the source text (e.g., regulators, journalists, competitors) before simulation starts.

### Phase 02 — Environment Setup & Persona Synthesis
- **Grounded Personas:** Each node is expanded into a behavioral profile covering role/backstory, core objectives, risk appetite, red lines, communication tone, and seeded document context.
- **World Parameters:** Defines round/burst limits, active social environments, optional external context enrichment, and whether automated evaluation runs post-synthesis.
- **Model Selection:** Allows overriding inference provider/model per session to compare quality, latency, and cost without redeploying the service.

### Phase 03 — Multi-Platform Simulation & Temporal Branching
Three complementary social dynamics capture distinct signaling modes:

| Environment | Interaction Style | What It Models |
| :--- | :--- | :--- |
| **Microblog Feed** | Short posts, reposts, likes, quotes | Rapid narrative spread, breaking shocks, sentiment cascades |
| **Threaded Forum** | Long-form posts, nested debates, votes | Policy arguments, coalition building, dissent |
| **Professional Network** | Formal announcements & commentary | Institutional positioning, executive signaling, reputational risk |

A branch-aware temporal orchestrator manages execution:
- Runs **bounded micro-bursts** rather than a single monolithic loop.
- Injects **exogenous shocks** (unexpected events or perturbations) to test resilience.
- Maintains a **branch state tree** tracking scenario forks and relative branch likelihoods.
- Compacts raw activity into **epoch summaries** and updates **agent episodic memory** so context remains bounded.
- Supports **graceful stop/resume**, preserving partial simulation state for inspection or continuation.

### Phase 04 — Sourced Intelligence Briefing & Evaluation
- **ReACT Report Loop:**
  1. *Outline Planning:* Derives strategic sections from the scenario scope and observed themes.
  2. *Evidence Gathering:* Queries graph memory, vector retrieval, simulation event logs, and optional live news sources.
  3. *Section Drafting & Reflection:* Writes each section independently, attaches traceable citations (quotes, events, agent testimonies), and runs self-review checks.
- **Automated Evaluation:** Optionally invokes DeepEval metrics (Correctness, Answer Relevancy, Faithfulness) using a judge model to flag omissions or hallucinations.

### Phase 05 — Interactive Agent Interrogation
- **1-on-1 Entity Uplink:** Analysts question an individual simulated stakeholder in character, grounded in its persona and observed simulation memory.
- **Batch Survey:** Broadcasts a single hypothetical policy change or shock to multiple agents simultaneously to compare reactions side by side.

---

## 3. Cross-Cutting Concerns

- **Observability & Cost Accounting:** Every LLM call can be recorded with operation/phase name, model, provider, input tokens, and output tokens to support cost breakdowns and regression analysis.
- **Session Isolation & Archive:** Simulations, graphs, reports, and interrogation logs are scoped to user sessions so prior runs can be reopened, compared, or audited.
- **Failure Isolation:** Long-running tasks support explicit cancellation paths and partial-state retention so transient provider errors or user stops do not discard completed phases.
- **Security Hygiene (Deployment Notes):** In production environments, API credentials, database keys, and CORS origin allowlists must be managed strictly via environment configuration and never committed to source control.

---

## 4. Key Design Trade-Offs

| Decision | Benefit | Trade-Off / Risk |
| :--- | :--- | :--- |
| **Graph memory vs. flat RAG chunks** | Captures multi-hop relationships and entity identity across rounds | Extra upfront extraction latency and sensitivity to alias deduplication errors |
| **Multi-platform vs. single feed** | Separates viral public reaction from formal institutional stances | Higher token volume and more orchestration complexity |
| **Bounded bursts & epoch compaction** | Controls prompt growth, enables shock injection and branching | Summarization loss can drop subtle early-round details |
| **ReACT synthesis vs. single-shot prompt** | Stronger grounding, targeted retrieval, traceable citations | Higher latency and more LLM calls per report |
| **LLM-as-a-judge evaluation** | Repeatable, scalable regression screening across runs | Judge bias, score variance, and non-zero evaluation cost |
