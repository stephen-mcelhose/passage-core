---
type: runbook
title: Reproduce All Actionable Knowledge & Context Graph Experiments
description: End-to-end procedure to run and verify all Python and Go experiment scripts in actionable-knowledge-with-context-graphs against their documented outputs.
resource: experiments/actionable-knowledge-with-context-graphs/runbooks/reproduce-all-experiments.md
tags: [runbook, reproducibility, catrace, markov, aip, experiments]
timestamp: 2026-12-09T03:03:04Z
---

# Reproduce All Actionable Knowledge & Context Graph Experiments

## When to use this runbook

Use this runbook whenever you want to verify that all Python and Go scripts in `experiments/actionable-knowledge-with-context-graphs/scripts/` execute cleanly and reproduce the exact analytical and synthetic outputs cited in the experiment reports.

## Prerequisites

1. **`uv` installed** (for isolated Python 3.13+ runs without mutating your system environment):
   ```bash
   uv --version
   ```
   *Expected*: prints `uv <version>`.

2. **Go 1.24+ installed** (only required for Step 7, `catrace_aip_analysis.go`):
   ```bash
   go version
   ```
   *Expected*: `go version go1.24...` or higher.

3. **Local `catrace` checkout** (optional, only required for Step 7 if `github.com/stephen-mcelhose/catrace` is not fetched from remote):
   ```bash
   ls ~/repos/catrace/go.mod
   ```
   *Expected*: file exists.

4. **Working directory set to the experiment folder**:
   ```bash
   cd experiments/actionable-knowledge-with-context-graphs
   ```

## Steps

### Step 1 — Run AIP Cohort Fundamental Matrix (`catrace_mfpt_analysis.py`)

```bash
uv run --with numpy python3 scripts/catrace_mfpt_analysis.py
```

*Expected*:
- Human Prose Baseline: `27.70` exec visits, `29.70` total MFPT, `Pass=58.5%, Fail=31.9%, Timeout=9.6%`
- AIP Compiled Skill Graph: `25.60` exec visits, `27.60` total MFPT, `Pass=70.4%, Fail=21.5%, Timeout=8.1%`
- Prose-Only Stratum: Human `37.20` (`53.3%` pass) vs AIP `30.40` (`66.7%` pass)

### Step 2 — Run 5-Scenario Policy Sensitivity Sweep (`markov_policy_simulator.py`)

```bash
uv run --with numpy --with pandas python3 scripts/markov_policy_simulator.py
```

*Expected*:
- Scenario 1: `77.6%`, `40.24` MFPT, `0.240` bits
- Scenario 2: `77.6%`, `35.33` MFPT, `0.264` bits
- Scenario 3: `82.0%`, `41.63` MFPT, `0.264` bits
- Scenario 4: `66.9%`, `39.84` MFPT, `0.228` bits
- Scenario 5: `80.4%`, `39.14` MFPT, `0.261` bits

### Step 3 — Run 150-Trial Catchment Benchmark (`batch_streaming_digital_twin_simulation.py`)

```bash
uv run --with numpy python3 scripts/batch_streaming_digital_twin_simulation.py
```

*Expected*:
- `759` inline streaming events across `150` sessions (seed `42`)
- Naive `29` states (`6728` bytes) vs Protected `8` states (`512` bytes, `92.4%` dense float64 reduction)
- Promoted: `['Tool_C_DataClean']`; Binned: `23` states into `S_Catchment`
- MFPT `5.06` steps, Pass `83.3%`, Fail `16.7%`, Timeout `0.0%`, `H(P) = 0.0000 bits`

### Step 4 — Run 100-Trial Streaming Promotion Test (`test_memory_protected_streaming.py`)

```bash
uv run --with numpy --with pandas python3 scripts/test_memory_protected_streaming.py
```

*Expected*:
- Naive `17` states (`2312` bytes) vs Protected `7` states (`392` bytes)
- MFPT `5.88` steps, Predicted Pass Rate `73.0%`
- Promoted: `['Tool_C_DataClean']`; Binned: `11` states

### Step 5 — Run Schur Trace Collapse & Tiered Decay Demo (`matrix_transformation_pipeline.py`)

```bash
uv run --with numpy --with pandas python3 scripts/matrix_transformation_pipeline.py
```

*Expected*:
- `Direct Boundary Transition Probability (S0 -> S3 Quality Gate): 1.0000`
- `Expanded Boundary Transition (S0 -> S3 Quality Gate): 1.0000`
- `Tiered MFPT Expected Steps: 2.53`, `Pass: 70.8%, Fail: 29.2%`

### Step 6 — Run KG vs TG Synthetic Monte Carlo (`knowledge_vs_tool_graph_optimization.py`)

```bash
uv run --with numpy python3 scripts/knowledge_vs_tool_graph_optimization.py
```

*Expected*:
- Baseline: `84.5%`, `5.84` steps, `56` pitfalls
- Strategy A (Tool-Graph): `88.5%`, `4.99` steps, `55` pitfalls
- Strategy B (Knowledge-Graph): `98.0%`, `3.00` steps, `4` pitfalls
- Strategy C (Dual-Graph): `99.0%`, `2.25` steps, `4` pitfalls

### Step 7 — Verify Go `catrace` Companion (`catrace_aip_analysis.go`)

Run in an ephemeral temp directory so no untracked `go.mod` is left in the experiment folder:

```bash
TMPDIR=$(mktemp -d) && mkdir -p "$TMPDIR/mod" && \
cp scripts/catrace_aip_analysis.go "$TMPDIR/mod/" && \
(cd "$TMPDIR/mod" && \
  go mod init verify && \
  go mod edit -replace github.com/stephen-mcelhose/catrace="$HOME/repos/catrace" && \
  go mod tidy && \
  go vet ./... && \
  go run catrace_aip_analysis.go) && \
rm -rf "$TMPDIR"
```

*Expected*: `go vet` exits 0; output matches Step 1 (`29.70` / `27.60` overall MFPT; `37.20` / `30.40` prose-only MFPT).

## Verification

Run the quick pass/fail check across all 6 Python scripts:

```bash
for f in scripts/*.py; do
  uv run --with numpy --with pandas python3 "$f" >/dev/null && echo "OK: $f" || echo "FAIL: $f"
done
```

*Expected*: every script prints `OK: scripts/<name>.py` with exit code `0`.

## Rollback

All commands in this runbook are read-only and execute in ephemeral `uv` / `/tmp` environments. No repository files are modified; if a temp directory remains after an interrupted Step 7, remove it with `rm -rf "$TMPDIR"`.
