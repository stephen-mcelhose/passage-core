---
type: runbook
title: Stream Runtime Telemetry via Boundary Adapters into catrace/stream
description: Operational guide for translating native agent runtime logs into catrace/stream.Event via thin boundary adapters and running live kernel estimation and trace projection.
resource: experiments/actionable-knowledge-with-context-graphs/runbooks/stream-adapter-and-telemetry.md
tags: [runbook, catrace, stream, adapters, telemetry, trace]
timestamp: 2026-12-09T03:03:04Z
---

# Stream Runtime Telemetry via Boundary Adapters into `catrace/stream`

## When to use this runbook

Use this runbook when connecting a live or recorded agent runtime log stream (OTel, LangGraph, NAMS Redis, BenchFlow ACP, or custom JSONL) to `github.com/stephen-mcelhose/catrace/stream` without forcing upstream runtimes to change their native wire schema.

## Prerequisites

1. **`catrace` repository available** (locally at `~/repos/catrace` or via Go module import `github.com/stephen-mcelhose/catrace/stream`).
2. **Sample runtime trace file** (JSONL) from your agent runtime.
3. **Go 1.24+** and **`jq`** installed:
   ```bash
   go version && jq --version
   ```
   *Expected*: Go 1.24+ and `jq` print their versions.

## Steps

### Step 1 — Map Native Runtime Events to `catrace/stream.Event`

Write a thin boundary adapter (in Go or `jq`) that translates each native log record into `catrace/stream.Event`:

```json
{
  "type": "<tool_call | quality_gate | terminal>",
  "event": "<optional fallback when type is empty>",
  "status": "<optional status suffix, e.g. pass | fail | timeout | retry>",
  "data": { "phase": "<optional sub-phase>" }
}
```

`Event.CanonicalState()` derives the Markov state name as `<type or event>[:<status or data.phase>]`.

Example `jq` adapter from a generic `{session_id, kind, outcome}` log:

```bash
jq -c '{type: .kind, status: .outcome}' raw_runtime.jsonl > adapted_events.jsonl
```

*Expected*: `adapted_events.jsonl` contains one JSON object per line with non-empty `type` (or `event`).

### Step 2 — Configure `stream.Estimator` and Session Boundaries

In your Go telemetry consumer:
1. Initialize `est := stream.NewEstimator(halfLife)` (`halfLife > 0` enables exponential decay `exp(-ln(2)/halfLife)` in observed transitions; `halfLife <= 0` uses raw counts).
2. Feed events with `stream.IngestJSONL(r, est.ObserveNext)`.
3. Call `est.ResetSequence()` whenever `session_id` changes so terminal states from session $n$ do not create false edges into session $n+1$.
4. Apply frequency-based catchment binning upstream if the runtime emits high-cardinality transient error strings (since `Estimator.intern()` maintains an open vocabulary).

### Step 3 — Build Kernel, Project Trace, and Run Diagnostics

```go
k, err := est.Kernel() // un-damped row-stochastic *catrace.Kernel
// Optional: collapse hidden states B into boundary subset S
tr, err := k.Trace(boundaryIndices, 1e-9)
// Rank single-row perturbations reducing MFPT to TargetState
report, err := stream.AnalyzeAndSuggest(tr, stream.SuggestConfig{
    TargetState: "terminal:pass",
    Epsilon:     0.10,
    TopK:        5,
})
```

*Expected*:
- `k.Trace(...)` returns a row-stochastic boundary kernel (or returns a linear-solve error if hidden states $B$ form a non-transient trap).
- `report.Suggestions` lists top state transitions ranked by negative `MFPTDelta`.

## Verification

1. Confirm adapted JSONL lines parse cleanly without skips:
   - Check `skipped == 0` returned from `stream.IngestJSONL`.
2. Confirm kernel validity:
   - `k.Validate(1e-9)` returns `nil`.
   - `k.Classes(1e-12)` shows expected transient vs absorbing/recurrent classes.
3. Confirm trace reduction:
   - `tr.IsTraceOf(k, boundaryIndices, 1e-9)` returns `true`.

## Rollback

Adapters are read-only consumers at the telemetry boundary and do not mutate agent runtime state or upstream log schemas. To roll back, detach the adapter/stream consumer from the log sink and discard `adapted_events.jsonl`.
