# Actionable Knowledge with Context Graphs — Experiment Index

**Primary Reference:** Blumenfeld, Z., & Webber, J. *AIP: A Graph Representation for Learning and Governing Agent Skills.* [arXiv:2606.04781 (PDF)](https://arxiv.org/pdf/2606.04781)

This experiment bundle is organized into **3 sub-experiments**, a cross-cutting review, and executable OKF runbooks:

## Sub-Experiment 1 — Empirical AIP Cohort MFPT Analysis
| Concept | Type | Description |
| ------- | ---- | ----------- |
| [AIP & `catrace` Empirical Analysis](./aip_catrace_benchmark_results.md) | report | SkillsBench empirical baseline (27 tasks / 135 trials; strict pass `53.3% -> 67.4%`, non-zero reward `58.5% -> 70.4%`) paired with 6-state fundamental matrix $N=(I-Q)^{-1}$ MFPT analysis. |
| `scripts/catrace_mfpt_analysis.py` | script | Cohort-level fundamental matrix $N=(I-Q)^{-1}$ on AIP SkillsBench averages. |
| `scripts/catrace_aip_analysis.go` | script | Go `github.com/stephen-mcelhose/catrace` + `gonum/mat` companion matching `catrace_mfpt_analysis.py`. |

## Sub-Experiment 2 — Analytical Policy Sensitivity Sweep
| Concept | Type | Description |
| ------- | ---- | ----------- |
| [Markov Experimental Setup](./markov-experimental-setup.md) | setup | 3-dial analytical policy sensitivity setup ($\alpha, \theta, K$) over the 27 transcribed SkillsBench tasks. |
| [Markov Policy Optimization Report](./markov_policy_optimization_report.md) | report | Five representative sensitivity scenarios illustrating modeled pass probability, MFPT, and execution-loop branching entropy. |
| `scripts/markov_policy_simulator.py` | script | 5-scenario policy sensitivity sweep over 27 SkillsBench tasks. |

## Sub-Experiment 3 — Streaming Digital Twin & Catchment Memory Protection
| Concept | Type | Description |
| ------- | ---- | ----------- |
| [Digital Twin Experimental Setup](./digital-twin-experimental-setup.md) | setup | Analytical + `catrace/stream` telemetry architecture, `stream.Event` schema, and estimator update semantics. |
| [150-Trial Batch Streaming Digital Twin Report](./batch_streaming_digital_twin_report.md) | report | Seeded synthetic 150-trial / 759-event benchmark comparing naive state expansion vs frequency-based catchment binning. |
| `scripts/batch_streaming_digital_twin_simulation.py` | script | 150-trial / 759-event seeded catchment binning benchmark. |
| `scripts/test_memory_protected_streaming.py` | script | 100-trial online state-promotion benchmark. |
| `scripts/matrix_transformation_pipeline.py` | script | Schur complement trace collapse $P_S = P_{SS} + P_{SB}(I-P_{BB})^{-1}P_{BS}$ and tiered context-decay demo. |

## Cross-Cutting Synthesis, Companion Scripts & Runbooks
| Concept | Type | Description |
| ------- | ---- | ----------- |
| [Agent Review & Proposed Adjustments](./agent-review-and-proposed-adjustments.md) | review | Systems synthesis, discrete-time `catrace.Kernel.Trace` formalism, adversarial critique, tiered context-decay remediations, and testable hypotheses. |
| [Reproduce All Experiments](./runbooks/reproduce-all-experiments.md) | runbook | Step-by-step commands and expected outputs to verify all 6 Python scripts and the Go `catrace` companion. |
| [Stream Adapter & Telemetry](./runbooks/stream-adapter-and-telemetry.md) | runbook | How to translate native runtime logs into `catrace/stream.Event` via thin boundary adapters and run `Trace` + `AnalyzeAndSuggest` (`testdata/raw_runtime.jsonl`, `scripts/stream_adapter_demo.go`). |
| `scripts/knowledge_vs_tool_graph_optimization.py` | script | 200-trial synthetic KG vs TG Monte Carlo comparison (candidate for grounding in `~/repos/markov-oracle` holdout data or archiving). |
