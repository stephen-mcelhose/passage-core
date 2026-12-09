# Markov Analytical Policy Simulation: Optimizing AIP Agent Skills using catrace Metrics

**Date:** December 8, 2026  
**Sources & Frameworks:** Blumenfeld, Z., & Webber, J. *AIP: A Graph Representation for Learning and Governing Agent Skills* ([arXiv:2606.04781](https://arxiv.org/pdf/2606.04781)) & `catrace` Finite-State Markov Analysis (`github.com/stephen-mcelhose/catrace`)  
**Goal:** Demonstrate how absorbing-Markov metrics (MFPT, Fundamental Matrix $N$, Terminal Absorption $B$, and execution-loop branching entropy) provide a fast analytical policy-exploration layer before targeted live LLM benchmark trials.

> **Evidence Status**
> - **Published empirical baseline:** 27 SkillsBench task rewards and wall-clock values transcribed from Blumenfeld & Webber (arXiv:2606.04781).
> - **Reproducible analytical results:** Five illustrative policy-sensitivity scenarios produced by `scripts/markov_policy_simulator.py` under its explicit transition equations.

---

## 1. Concept: Analytical Markov Modeling of Agent Workflows

Running live agent benchmark evaluations (e.g. 5 Docker trials across 27 SkillsBench tasks with Claude Sonnet/Opus) is token-intensive, time-consuming (~10–15 hours total wall-clock), and noisy.

Instead of running live trials for every prompt edit or compiler rule change, **`catrace` models the agent loop as a 4-State Absorbing Markov Process**:
1. $S_0$: **Task Start** (Initial prompt / skill trigger)
2. $S_1$: **Execution Loop** (Tool calls, reasoning steps, script execution)
3. $S_2$: **Quality Gate** (Stage 6 Grounding $\ge 0.90$ & Coherence $\ge 0.60$ checks)
4. $S_3$: **Absorbing Terminal States** (`Pass`, `Fail`, `Timeout`)

### Policy Control Variables & Metric Definitions
Rather than rewriting prompts by hand, the analytical simulator explores three structural model parameters:
* **Scripting Ratio ($\alpha \in [0, 1]$):** Model parameter representing the fraction of procedural steps compiled into deterministic scripts vs left as LLM judgment (scales loop-exit probability in `scripts/markov_policy_simulator.py`).
* **Gate Rigor ($\theta \in [0.5, 1.0]$):** Operational quality-gate parameter (representing Stage 6 Grounding / Coherence thresholds); in the current simulator, scales single-pass acceptance linearly via `base_reward * (theta / 0.75)`.
* **Retry Control Parameter ($K \in [1, 5]$):** Shapes the Quality Gate retry propensity via `retry_p = (1 - single_pass_p) * (1 - 1/K)`. Note: in this 3-transient-state model, $K$ controls a geometric retry loop rather than enforcing a strict finite retry cap (which requires explicit retry-tier states as in `scripts/matrix_transformation_pipeline.py`).

**Metrics reported below:**
* **Modeled Pass Probability:** Terminal absorption probability $B_{0,\text{Pass}}$ from $B = NR$.
* **MFPT (Mean Steps):** Expected number of modeled transitions from $S_0$ to absorption, $(N\mathbf{1})_0$.
* **Mean Execution-Loop Branching Entropy ($H$, bits):** Mean binary Shannon entropy of the $S_1$ loop-continue vs loop-exit transition row across the 27 tasks (distinct from `catrace.Kernel.EntropyRate`, which is stationary entropy rate and equals 0 on absorbing chains).

---

## 2. Policy Sensitivity Parameter Sweep (27 Tasks / 5 Representative Scenarios)

We evaluated five representative sensitivity points across the 27 transcribed SkillsBench tasks using $N = (I - Q)^{-1}$:

| Policy Experiment Scenario | Scripting Ratio ($\alpha$) | Gate Rigor ($\theta$) | Retry Param ($K$) | Modeled Pass Prob. | Mean Steps (MFPT) | Exec-Loop Branching Entropy ($H$, bits) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. AIP-Informed Reference Scenario (v0.3a3 Spec)** | 0.35 | 0.75 | 3 | **77.6%** | **40.24** | **0.240** |
| **2. High-Scripting Distillation** | **0.85** | 0.75 | 3 | **77.6%** | **35.33** (-4.9 steps) | **0.264** |
| **3. Strict Quality Gate** | 0.85 | **0.90** | **5** | **82.0%** (+4.4%) | **41.63** (+1.4 steps) | **0.264** |
| **4. Minimal Scripting (Pure Prose)** | 0.05 | 0.60 | 2 | **66.9%** (-10.7%) | **39.84** | **0.228** |
| **5. Best-Performing Balanced Scenario** | **0.80** | **0.85** | **4** | **80.4%** (+2.8%) | **39.14** (-1.1 steps) | **0.261** |

---

## 3. Key Findings & Model Mechanics

1. **High Scripting ($\alpha=0.85$) lowers modeled MFPT without altering modeled pass probability:**
   Under the simulator's loop-exit equation, increasing $\alpha$ from 0.35 to 0.85 drops modeled MFPT from **40.24 steps down to 35.33 steps** (-12.2% transitions) while keeping modeled pass probability at 77.6% (since $\alpha$ does not enter the gate acceptance equation).
2. **Strict-gate scenario yields the highest modeled terminal-pass probability among the five examined scenarios:**
   Raising $\theta$ to 0.90 scales the simulator's single-pass acceptance parameter while $K = 5$ raises retry propensity, yielding **82.0%** modeled pass probability (+4.4 percentage points over the reference scenario) at +1.4 extra modeled steps. Readers should note this outcome reflects the simulator's explicit gate-pass parameterization rather than an empirical ROC/false-rejection curve.
3. **Minimal Scripting ($\alpha=0.05, \theta=0.60, K=2$) yields the lowest modeled pass probability (66.9%):**
   Directionally consistent with the AIP paper's empirical finding that unstructured prose increases execution variance.
4. **Low-Compute Analytical Scenario Evaluation:**
   The 5-scenario sweep across 27 tasks completes in **under 0.1 seconds** locally via $N = (I - Q)^{-1}$ (excluding prior empirical-data collection and calibration effort), compared to ~12 hours for equivalent live Docker benchmark trials.

---

## 4. Reproducible Code & Artifacts
* `scripts/markov_policy_simulator.py`: Runnable Python script executing the 5-scenario Markov sensitivity sweep.
* `scripts/catrace_mfpt_analysis.py`: Fundamental matrix module on AIP cohort averages.
* `scripts/catrace_aip_analysis.go`: Go companion using `github.com/stephen-mcelhose/catrace` and `gonum/mat`.

```text
Reproduction
- Script: scripts/markov_policy_simulator.py
- Command: uv run --with numpy --with pandas python3 scripts/markov_policy_simulator.py
- Python version: 3.13+
- Required packages: numpy, pandas
- Random seed: N/A (deterministic analytical calculation)
- Expected key outputs: 77.6% / 40.24, 77.6% / 35.33, 82.0% / 41.63, 66.9% / 39.84, 80.4% / 39.14
```
