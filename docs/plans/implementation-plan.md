# Implementation Plan: `passage-core`

## Lineage & Motivation

`passage-core` is inspired by and serves as the next step for [stephen-mcelhose/markov-oracle](https://github.com/stephen-mcelhose/markov-oracle), a Relate by Neo4j Hackathon project.

`markov-oracle` validated the core thesis empirically on an embedded single-file RelateDB (`.rl`) knowledge graph + provenance store (`data/markov.rl` + `data/provenance.rl`):
- 6 `(:TopicRouter)` core hubs routing to canonical operators
- Offline trace-guided graph refinement via `github.com/stephen-mcelhose/markov` (`solve.MFPTToTarget`, `solve.MFPTDelta`)
- **-38.5% MFPT** and 90% holdout pass rate (100% on Hard)

`passage-core` generalizes those hackathon mechanics into a domain-agnostic Go framework:
- **From offline batch-only → two-timescale (online + offline):** Fast-scale streaming Jensen-Shannon Divergence (`DriftScore`) triggers slow-scale topological evolution.
- **From flat provenance chains → formal Markov trace chains:** Partition global kernel $P$ into symbolic backbone hubs ($S$) and hidden neural spokes ($B$) to compute exact trace $P_S = P_{SS} + P_{SB}(I - P_{BB})^{-1}P_{BS}$ and dwell matrix $N = (I - P_{BB})^{-1}$.
- **From manual pitfall patches → algebraic trap & congestion detection:** Detect Cognitive Black Holes (singular $I - P_{BB}$) and trigger Hierarchical Hub Decomposition on high-entropy/high-backtracking hubs.
- **From hard `argmax` routing → Stochastic State Filter:** Preserve neural exploration via typed `ExcursionState` escape hatches.

---

## 1. Open Decisions (confirm before Milestone 1)

1. **Markov engine:** `github.com/stephen-mcelhose/markov` (already proven in `markov-oracle` with `solve.MFPTToTarget`/`MFPTDelta` + `reduce` trace operators) vs `github.com/stephen-mcelhose/catrace` (which has `stream.NewMonitor`/`AnalyzeAndSuggest` from the initial research docs).
2. **Graph substrate:** `github.com/relatedb/relate/clients/go` (`.rl` single-file embedded RelateDB, matching `markov-oracle`'s read-only live / guarded-write offline split) directly in Milestone 3, behind `domain.GraphStore` port from Milestone 0.
3. **Target dataset:** Seed `testdata/events.jsonl` from `markov-oracle`'s exported `data/provenance.rl` session traces, `catrace/testdata`, or a synthetic OTel/LangGraph trace corpus.

---

## 2. Package & Domain Architecture (Type-First)

```text
passage-core/
├── go.mod
├── cmd/passage/           # Cobra CLI (ingest, analyze, evolve)
├── internal/
│   ├── domain/            # Pure domain types & consumer-side ports
│   │   ├── state.go       # BackboneHub, Spoke, ExcursionState, CanonicalState
│   │   ├── topology.go    # BackboneSnapshot, HubCongestion, SplitProposal
│   │   ├── trajectory.go  # Event, Transition, TraceReport, DwellMatrix
│   │   └── ports.go       # GraphStore, KernelEngine, StateFilter, EventSource
│   ├── engine/            # Top-down orchestrator (two-timescale loop)
│   │   └── orchestrator.go
│   ├── filter/            # Stochastic State Filter & Excursion escape hatch
│   │   └── gate.go
│   ├── telemetry/         # Fast-scale monitor, DriftScore (JSD), trace/MFPT adapter
│   │   └── engine.go
│   ├── topology/          # Hierarchical Hub Decomposition & trap (singular I-P_BB) handler
│   │   └── evolve.go
│   └── db/                # relatedb (.rl) adapter + Cypher transactions
│       └── client.go
└── testdata/
    └── events.jsonl
```

---

## 3. Milestones

### Milestone 0 — Scaffold & Stub-First Compilation Gate
- `go mod init github.com/stephen-mcelhose/passage-core`.
- Define all domain types and ports in `internal/domain/`.
- Write top-down orchestrator in `internal/engine/orchestrator.go` as declarative domain prose with stubbed leaf functions.
- Add Cobra CLI skeleton in `cmd/passage/` (`--dry-run` / `--validate-only` on mutating commands).
- **Gate:** `go build ./... && go vet ./...` passes.

### Milestone 1 — Stochastic State Filter (`internal/filter`)
- Map embedding similarity scores → row-stochastic distribution (softmax/temperature).
- Entropy/confidence gate → weighted sample into Hub vs typed `ExcursionState` (no hard `argmax`).
- Deterministic RNG injection for reproducible tests.
- **Tests:** Table-driven (`type testCase struct`, `t.Context()`, `testify/require`) covering high-confidence hub hit, low-confidence excursion escape, NaN/empty similarity guards.

### Milestone 2 — Telemetry & Trace-Chain Engine (`internal/telemetry`)
- JSONL reader → `CanonicalState` mapping (`type`, `event`, `status`, `data.phase`).
- Markov adapter:
  - Partition $P$ into backbone $S$ and hidden spokes $B$.
  - Compute trace kernel $P_S = P_{SS} + P_{SB}(I - P_{BB})^{-1}P_{BS}$, fundamental dwell matrix $N = (I - P_{BB})^{-1}$, target-conditioned MFPT, and recurrent-class invariance check.
  - Detect **Cognitive Black Holes** (singular/non-invertible $I - P_{BB}$) and surface typed `TrapError` identifying the absorbing spoke set.
- Fast-scale online monitor: dual-window Jensen-Shannon Divergence (`DriftScore`) over backbone hubs.
- **Tests:** Known analytical 3–5 state chains (exact $P_S$, $N$, MFPT), singular spoke trap isolation, drift threshold trigger.

### Milestone 3 — Graph Substrate & Topology Evolution (`internal/db`, `internal/topology`)
- **Pure domain logic (`internal/topology`):**
  - **Mega-Node Congestion detector:** flag hubs exceeding thresholds on (1) outgoing transition entropy, (2) attached spoke semantic variance, (3) backtracking loop rate.
  - **A/B Evolve evaluator:** compare candidate trace matrix vs active backbone on target-conditioned MFPT + entropy rate + class-count invariance.
  - Emit deterministic `EvolutionPlan` (hub split / edge reweight / terminal trap injection).
- **RelateDB adapter (`internal/db`):**
  - `github.com/relatedb/relate/clients/go` implementing `domain.GraphStore` with `OpenReadOnly` for live routing and guarded parameterized Cypher transactions for offline/slow-scale mutations (pattern carried over from `markov-oracle`).
  - Queries: spoke→hub entry lookup, backbone highway routing, transactional hub split + weight update.
- **Tests:** Unit tests for congestion & A/B gating; integration tests against ephemeral `.rl` temp file.

### Milestone 4 — Two-Timescale Orchestrator & CLI (`internal/engine`, `cmd/passage`)
- Wire fast-scale loop (stream event → filter → append spoke → monitor `DriftScore`) and slow-scale trigger (drift threshold → perturbation/suggestion → A/B gate → transactional `.rl` update).
- CLI subcommands:
  - `passage ingest --input testdata/events.jsonl --db <path.rl>`
  - `passage analyze --db <path.rl> --targets <states>`
  - `passage evolve --db <path.rl> --dry-run`
- **Definition of Done (E2E Integration Test):** Replay `testdata/events.jsonl` end-to-end; assert MFPT improvement on candidate backbone, trap detection on injected loop, and zero-drift idempotency.

---

## 4. Quality Gates (every PR)
- Supacode worktree per milestone; PR via `gh pr create` (or `gh stack` for stacked milestones).
- `gofmt -w -s .`
- `go vet ./... && go test -race ./...`
- Table-driven `testCase struct` with RFC 2119 contract names.
