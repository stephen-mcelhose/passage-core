# Digital Twin Experimental Setup: Agent Skill Optimization via Markov Chains & Live Log Streaming

**Date:** December 8, 2026  
**Sources & Frameworks:** Blumenfeld, Z., & Webber, J. *AIP: A Graph Representation for Learning and Governing Agent Skills* ([arXiv:2606.04781](https://arxiv.org/pdf/2606.04781)) & `catrace` (`github.com/stephen-mcelhose/catrace`, `stream` + Markov Analysis)  
**Document Purpose:** Specification of the analytical and streaming Digital Twin architecture for exploring and monitoring autonomous agent skill graph execution.

> **Evidence Status**
> - **Published empirical baseline:** AIP/SkillsBench task rewards, pass rates, and descriptive timing figures from Blumenfeld & Webber (arXiv:2606.04781).
> - **Reproducible analytical results:** Five sensitivity scenarios computed by `scripts/markov_policy_simulator.py`.
> - **Streaming architecture specification:** Aligned with `github.com/stephen-mcelhose/catrace/stream` (`Event`, `IngestJSONL`, `Estimator`, `AnalyzeAndSuggest`).

---

## 1. Executive Summary & One-Liner

> **"An analytical and streaming Digital Twin architecture that models an agent's perceive-decide-act loop as an absorbing Markov chain—predicting step counts (MFPT), pass rates, and execution entropy instantly from offline data or live telemetry feeds without requiring costly LLM benchmark trials."**

---

## 2. Empirical Grounding: The Real-World Baseline (AIP Paper)

The simulation is anchored on empirical trial data from the Agent Instruction Protocol (AIP) paper evaluated on the **SkillsBench** benchmark:

* **Dataset Scale:** 27 real-world agent tasks across 8 domains (24-task stratified cohort + 3 supplementary tasks), evaluated under 5 independent trials per task (135 total trial runs) using Claude Sonnet.
* **Core Comparison:** Human-curated Markdown prose instructions vs. AIP-compiled execution graphs (`SKILL.md` + Python scripts + input/output schemas).
* **Key Paper Metrics:**
  * **Mean Task Reward:** Raised from **0.599 to 0.705** ($\Delta = +0.106$, Wilcoxon $p = 0.0107$).
  * **Pass Rate:** Increased from **53.3% to 67.4%** across trials.
  * **Prose-Only Timing (Descriptive):** In the paper's prose-only subgroup, AIP was associated with a mean wall-clock reduction of **190.1s** per trial; aggregate timing comparisons ($p = 0.2691$) are descriptive rather than statistically significant.

---

## 3. Mathematical Digital Twin Architecture (`catrace` Model)

Instead of executing live Docker sandboxes for every prompt or skill modification, the Digital Twin abstracts the execution lifecycle into a **4-stage lifecycle abstraction with 3 transient states and 3 absorbing terminal outcomes** (6 states total):

$$\text{S}_0 \text{ (Start)} \longrightarrow \text{S}_1 \text{ (Execution Loop)} \longrightarrow \text{S}_2 \text{ (Quality Gate)} \longrightarrow \{\text{Pass}, \text{Fail}, \text{Timeout}\}$$

### Mathematical Engine
Using `catrace`'s fundamental matrix formulation:
$$N = (I - Q)^{-1}$$

* **Transient State Matrix ($Q$):** Transitions between execution turns ($S_1$) and verification gates ($S_2$).
* **Fundamental Matrix ($N$):** Matrix entry $N_{ij}$ represents the expected number of visits to state $j$ given start at state $i$.
* **Mean First-Passage Time (MFPT):** Summing rows of $N$ gives the exact expected step count to reach completion.
* **Absorption Probabilities ($B = N \cdot R$):** Yields the exact predicted probabilities of ending in `Pass`, `Fail`, or `Timeout`.

---

## 4. Policy Control Levers & Offline Parameter Sweep

Task-level mean rewards and wall-clock values are transcribed from Blumenfeld & Webber (arXiv:2606.04781); the simulator (`scripts/markov_policy_simulator.py`) constructs transition probabilities from three structural model parameters and evaluates 5 representative sensitivity points in **under 0.1 seconds** locally (excluding data collection and calibration):

1. **Scripting Ratio ($\alpha \in [0, 1]$):** Model parameter representing the fraction of procedural steps compiled into deterministic Python scripts vs. LLM reasoning (scales loop-exit probability).
2. **Gate Rigor ($\theta \in [0.5, 1.0]$):** Operational quality-gate parameter (representing Stage 6 Grounding $\ge 0.90$ and Coherence $\ge 0.60$ verifiers; scales single-pass acceptance linearly in the current simulator).
3. **Retry Control Parameter ($K \in [1, 5]$):** Shapes geometric retry propensity at the Quality Gate (`retry_p = (1 - single_pass_p) * (1 - 1/K)`); a strict finite retry cap requires explicit retry-tier states.

### Parameter Sweep Results (27 Tasks / 5 Representative Scenarios)

| Policy Experiment Scenario | Scripting Ratio ($\alpha$) | Gate Rigor ($\theta$) | Retry Param ($K$) | Modeled Pass Prob. | Mean Steps (MFPT) | Exec-Loop Branching Entropy ($H$, bits) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. AIP-Informed Reference Scenario** | 0.35 | 0.75 | 3 | **77.6%** | **40.24** | **0.240** |
| **2. High-Scripting Distillation** | **0.85** | 0.75 | 3 | **77.6%** | **35.33** (-12.2% steps) | **0.264** |
| **3. Strict Quality Gate + High Retry Param** | 0.85 | **0.90** | **5** | **82.0%** (+4.4% pass) | **41.63** (+1.4 steps) | **0.264** |
| **4. Minimal Scripting (Pure Prose)** | 0.05 | 0.60 | 2 | **66.9%** (-10.7% pass) | **39.84** | **0.228** |
| **5. Best-Performing Balanced Scenario** | **0.80** | **0.85** | **4** | **80.4%** (+2.8% pass) | **39.14** (-1.1 steps) | **0.261** |

---

## 5. Live Telemetry & Real-Time Log Streaming (`catrace/stream`)

To transition this static simulation into a continuous, real-time Digital Twin in production, live event logs are ingested directly using `catrace`'s `stream` package.

```
+------------------------+      +--------------------------+      +-------------------------+
| Live Agent Runtime     | ---> | Event-to-State Mapper    | ---> | catrace / stream        |
| (NAMS / BenchFlow logs)|      | (Lightweight JSON Filter)|      | (IngestJSONL/Estimator) |
+------------------------+      +--------------------------+      +-------------------------+
                                                                               |
                                                                               v
                                                                  +-------------------------+
                                                                  | Live MFPT & Entropy     |
                                                                  | Diagnostics             |
                                                                  | (AnalyzeAndSuggest)     |
                                                                  +-------------------------+
```

### Event-to-State Mapping Spec & `catrace/stream` JSONL Schema
`catrace/stream` (`github.com/stephen-mcelhose/catrace/stream`) decodes sequential JSONL events using `stream.Event` (`type`, `event`, `status`, `data`) and maps each line to a canonical Markov state via `Event.CanonicalState()`:

```json
{
  "type": "tool_call | quality_gate | terminal",
  "event": "optional fallback event name when type is empty",
  "status": "optional status suffix (e.g. pass, fail, timeout, retry)",
  "data": { "phase": "optional sub-phase suffix", "session_id": "trial_001", "attempt": 1 }
}
```

Events are assumed ordered per session; call `Estimator.ResetSequence()` between independent sessions so terminal states do not bleed into the next session's start state.

| Live Runtime Event Payload | Mapped `catrace` Markov State | Error / Routing Semantics |
| :--- | :--- | :--- |
| `LLM Reasoning Turn` / `ToolCall` | `Step_Execution` ($S_1$) | Transient loop iteration or tool run |
| Recoverable transient tool/API error | `S_Catchment` (or promoted tool state) | Transient; recovers back to `Step_Execution` (binned if below frequency threshold) |
| `Stage 6 Quality Gate` / `Verifier Exec` | `Quality_Gate` ($S_2$) | Transient verification check; may retry to $S_1$ or absorb |
| `Verifier Reward == 1.0` | `Pass` (Absorbing) | Terminal success |
| `Verifier Reward < 1.0` / Unrecoverable error | `Fail` (Absorbing) | Terminal failure after retries exhausted or fatal error |
| Harness step cap, wall-clock cap, or idle cap | `Timeout` (Absorbing) | Terminal timeout |

### Streaming Pipeline Components & Estimator Policy (`catrace/stream`)
1. **`IngestJSONL(r, observe)`:** Streams JSONL lines, skips malformed lines without aborting, and invokes `observe(ev.CanonicalState())` for each non-empty state.
2. **`Estimator` (`NewEstimator(halfLife)`):** Maintains exponentially decayed (EMA) transition counts (`decay = exp(-ln(2)/halfLife)`, or raw counts when `halfLife <= 0`) via `ObserveNext(state)` / `ObserveTransition(from, to, weight)` and builds an un-damped row-stochastic `*catrace.Kernel` (`Unvisited rows become absorbing self-loops P[i][i] = 1.0`). Because `Estimator.intern()` uses an unbounded open vocabulary, frequency-based catchment filtering (`scripts/test_memory_protected_streaming.py`, `scripts/batch_streaming_digital_twin_simulation.py`) is used upstream when bounding matrix dimensions.
3. **`AnalyzeAndSuggest(k, cfg)`:** Computes `k.EntropyRate(2)`, `k.Classes(1e-12)`, baseline `MeanFirstPassage` to `TargetState`, and ranks single-row perturbations by `MFPTDelta`.

---

## 6. Associated Code & Reproduction

* **`scripts/markov_policy_simulator.py`:** Runnable Python script executing the 5-scenario Markov sensitivity sweep across 27 tasks.
* **`markov_policy_optimization_report.md`:** Executive Markdown report detailing the sensitivity sweep results.
* **`scripts/catrace_mfpt_analysis.py`:** Core fundamental matrix math module ($N = (I - Q)^{-1}$).
* **`scripts/catrace_aip_analysis.go`:** Go companion using `github.com/stephen-mcelhose/catrace` and `gonum/mat`.

```text
Reproduction
- Script: scripts/markov_policy_simulator.py
- Command: uv run --with numpy --with pandas python3 scripts/markov_policy_simulator.py
- Python version: 3.13+
- Required packages: numpy, pandas
- Random seed: N/A (deterministic analytical calculation)
- Expected key outputs: Reference 77.6% / 40.24 MFPT; High-Scripting 77.6% / 35.33 MFPT; Strict Gate 82.0% / 41.63 MFPT
```
