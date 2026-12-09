# Contributing to `passage-core`

## Workflow

1. Create a feature branch off `main` (never commit directly to `main`).
2. Keep changes focused and well-scoped.
3. Run all relevant checks locally before opening a PR:
   - Python: `python -m py_compile *.py && python test_memory_protected_streaming.py`
   - Go (once Go packages are added): `gofmt -w -s . && go vet ./... && go test -count=1 ./...`
4. Open a pull request against `main` using the PR template.

## Merge Policy

- `main` is protected: PRs require review from `CODEOWNERS`, resolved conversations, and linear history.
- All PRs are **squash-merged** and branches are automatically deleted on merge.
