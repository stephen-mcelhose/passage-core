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

1. **Local `catrace` repository available** at `$HOME/repos/catrace`:
   ```bash
   ls "$HOME/repos/catrace/go.mod"
   ```
   *Expected*: file exists.

2. **Go 1.24+** and **`jq`** installed:
   ```bash
   go version && jq --version
   ```
   *Expected*: Go 1.24+ and `jq` print their versions.

3. **Working directory set to the experiment folder** (with sample fixture `testdata/raw_runtime.jsonl`):
   ```bash
   cd experiments/actionable-knowledge-with-context-graphs && ls testdata/raw_runtime.jsonl
   ```
   *Expected*: `testdata/raw_runtime.jsonl` exists (16 sample events across 3 sessions).

## Steps

### Step 1 — Translate Native Runtime Logs to `catrace/stream.Event` via a Boundary Adapter

Use a thin boundary adapter (`jq` or Go) to project native runtime fields into `catrace/stream.Event` (`type`, `event`, `status`, `data`). `Event.CanonicalState()` derives `<type or event>[:<status or data.phase>]`:

```bash
TMPDIR=$(mktemp -d)
jq -c '{type: .kind, status: .outcome}' testdata/raw_runtime.jsonl > "$TMPDIR/adapted_events.jsonl"
wc -l "$TMPDIR/adapted_events.jsonl"
```

*Expected*: `16` lines written to `$TMPDIR/adapted_events.jsonl`.

### Step 2 — Ingest, Estimate Kernel, Project `Trace`, and Run `AnalyzeAndSuggest`

Run `scripts/stream_adapter_demo.go` in an ephemeral Go module so no untracked `go.mod` is left in the repo. The script calls `stream.IngestJSONL`, resets sequence boundaries on terminal events (`est.ResetSequence()`), builds the un-damped kernel (`est.Kernel()`), validates it, projects out hidden `tool_call:*` states via `k.Trace(...)`, verifies `tr.IsTraceOf(...)`, and runs `stream.AnalyzeAndSuggest`:

```bash
mkdir -p "$TMPDIR/mod" && \
cp scripts/stream_adapter_demo.go "$TMPDIR/mod/" && \
(cd "$TMPDIR/mod" && \
  go mod init verify && \
  go mod edit -replace github.com/stephen-mcelhose/catrace="$HOME/repos/catrace" && \
  go mod tidy && \
  go vet ./... && \
  go run stream_adapter_demo.go "$TMPDIR/adapted_events.jsonl")
```

*Expected*:
```text
Ingested: observed=16 skipped=0
Kernel states (8): [start tool_call:ok quality_gate:pass terminal:pass quality_gate:retry tool_call:error quality_gate:fail terminal:fail]
Classes: transient=[0 1 2 4 5 6] recurrent=[[7] [3]]
Trace boundary states (6): [start quality_gate:pass terminal:pass quality_gate:retry quality_gate:fail terminal:fail] (IsTraceOf=true)
AnalyzeAndSuggest: baseline_mfpt=+Inf entropy_rate=0.0000 bits suggestions=3
```

*(Note: `baseline_mfpt=+Inf` and `entropy_rate=0.0000 bits` are expected on an absorbing chain containing a `terminal:fail` sink.)*

## Verification

Confirm all 4 checks passed in Step 2 output:
- `observed=16 skipped=0` (clean adapter translation)
- `k.Validate(1e-9)` and `go vet ./...` exited `0`
- `IsTraceOf=true` (exact boundary trace reduction)
- `suggestions=3` returned from `stream.AnalyzeAndSuggest`

Clean up temp workspace:
```bash
rm -rf "$TMPDIR"
```

## Rollback

Adapters are read-only consumers at the telemetry boundary and do not mutate agent runtime state or upstream log schemas. Remove `$TMPDIR` (`rm -rf "$TMPDIR"`) to leave the workspace unchanged.
