# AGENTS.md — `passage-core`

Guide for coding agents and contributors working in `passage-core`.

## Overview

`passage-core` implements a **neuro-symbolic hub-and-spoke graph architecture** optimizing Mean First-Passage Time (MFPT) via Markov trace-chain operators:

$$P_S = P_{SS} + P_{SB}(I - P_{BB})^{-1}P_{BS}$$

Core references live under `docs/`:
- `docs/paper/optimizing-mfpt-in-ns-via-trace-chain-topologies.md`
- `docs/research/project-initialization/mfpt_neuro_symbolic_architecture.md`
- `docs/research/project-initialization/neuro_symbolic_glossary.md`

## Repository Workflow

- **Branching:** Always work on a feature branch (or isolated git worktree); never commit directly to `main`.
- **Pull Requests:** Open a PR against `main`. PRs are squash-merged with linear history and automatic branch deletion.
- **Agent Artifacts:** Store local issue notes, plans, or skills under `.agents/` (`plans/`, `issues/`, `skills/`).

## Engineering Standards

- **Domain Fidelity:** Keep mathematical terminology consistent with `docs/research/project-initialization/neuro_symbolic_glossary.md`.
- **Determinism:** Seed stochastic simulations explicitly so empirical experiments are reproducible.
- **Go Standards** (for `cmd/` and `internal/`):
  - Table-driven tests with `type testCase struct` defined inside the test function.
  - Use `t.Context()` for test contexts and `github.com/stretchr/testify/require` for fail-fast assertions.
  - Use uppercase RFC 2119 keywords in `testCase.name` for contract behaviors (never in `TestFoo` function names).
  - Run `gofmt -w -s`, `go vet ./...`, and `go test -count=1 ./...` before committing.
- **Python Standards** (for simulations/experiments):
  - Verify `python -m py_compile *.py` and `python test_memory_protected_streaming.py` pass with zero errors.
- **Security:** Never commit `.env` files, keys, or credentials.
