# passage-core

Neuro-symbolic hub-and-spoke graph architecture optimizing Mean First-Passage Time (MFPT) via Markov trace-chain operators.

> **Lineage:** Inspired by and built as the next step from [stephen-mcelhose/markov-oracle](https://github.com/stephen-mcelhose/markov-oracle), a Relate by Neo4j Hackathon project that demonstrated **-38.5% MFPT** via offline trace-guided topological optimization over embedded RelateDB (`.rl`) single-file graphs. `passage-core` generalizes that prototype into a reusable, domain-agnostic engine adding formal trace-chain compression ($P_S$), fundamental dwell matrices ($N$), algebraic trap detection, stochastic excursion filtering, and online drift-triggered evolution.

## Overview

`passage-core` pairs a compact **symbolic backbone (hubs)** with peripheral **neural embeddings (spokes)** so autonomous agents route globally across governed symbolic states while integrating out hidden neural excursions via the Markov trace operator:

$$P_S = P_{SS} + P_{SB}(I - P_{BB})^{-1}P_{BS}$$

Key properties:
- **MFPT-driven routing** without artificial damping/teleportation factors
- **Algebraic trap detection** when $(I - P_{BB})$ becomes singular in hidden spoke loops
- **Hierarchical hub decomposition** to mitigate mega-node congestion
- **Stochastic state filter** with typed excursion states to preserve neural exploration

## Documentation

- [Implementation Plan](docs/plans/implementation-plan.md)
- [Paper: Optimizing MFPT in Neuro-Symbolic Systems via Trace-Chain Topologies](docs/paper/optimizing-mfpt-in-ns-via-trace-chain-topologies.md)
- [Reference Architecture](docs/research/project-initialization/mfpt_neuro_symbolic_architecture.md)
- [Neuro-Symbolic Glossary](docs/research/project-initialization/neuro_symbolic_glossary.md)
- [Initial Exploration Notes](docs/research/project-initialization/initial.md)
- [Summarization Adaptation Notes](docs/research/project-initialization/adapt-to-summarization.md)
- [Podcast Script Record](docs/research/project-initialization/podcast_summarization.md)

## Planned Layout

```text
passage-core/
├── cmd/passage/        # Entry point wiring telemetry stream to graph substrate
├── internal/
│   ├── db/             # Embedded graph storage & Cypher execution (relatedb)
│   ├── filter/         # Stochastic State Filter & Excursion handlers
│   └── telemetry/      # Live log ingestion, monitors, and trace-chain wrappers
├── testdata/           # Empirical agent execution traces (events.jsonl)
└── docs/               # Paper and architectural research
```
