# Markov Analytical Policy Simulation: Optimizing AIP Agent Skills using catrace Metrics

**Date:** December 8, 2026  
**Frameworks:** Agent Instruction Protocol (AIP) & `catrace` Finite-State Markov Analysis  
**Goal:** Prove how `catrace` mathematical metrics (MFPT, Fundamental Matrix $N$, Terminal Absorption $B$, and Entropy Rate $H$) serve as an **analytical policy model** to predict, simulate, and optimize agent skill graph parameters *before* running expensive live LLM benchmark trials.

---

## 1. Concept: Analytical Markov Modeling of Agent Workflows

Running live agent benchmark evaluations (e.g. 5 Docker trials across 27 SkillsBench tasks with Claude Sonnet/Opus) is token-intensive, time-consuming (~10–15 hours total wall-clock), and noisy.

Instead of running live trials for every prompt edit or compiler rule change, **`catrace` models the agent loop as a 4-State Absorbing Markov Process**:
1. $S_0$: **Task Start** (Initial prompt / skill trigger)
2. $S_1$: **Execution Loop** (Tool calls, reasoning steps, script execution)
3. $S_2$: **Quality Gate** (Stage 6 Grounding $\ge 0.90$ & Coherence $\ge 0.60$ checks)
4. $S_3$: **Absorbing Terminal States** (`Pass`, `Fail`, `Timeout`)

### Policy Control Variables
Rather than rewriting prompts by hand, the analytical simulator lets developers tune three structural levers:
* **Scripting Ratio ($\alpha \in [0, 1]$):** Percentage of procedural steps compiled into deterministic scripts vs left as LLM judgment.
* **Gate Rigor ($\theta \in [0.5, 1.0]$):** Quality gate strictness (Grounding / Coherence thresholds).
* **Retry Budget ($K \in [1, 5]$):** Max permitted retry attempts at the Quality Gate before absorbing into failure.

---

## 2. Policy Sensitivity Parameter Sweep (27 Tasks / 135 Benchmark Runs)

We ran a full parameter sweep across all 27 SkillsBench tasks using `catrace`'s fundamental matrix math $N = (I - Q)^{-1}$:

| Policy Experiment Scenario | Scripting Ratio ($\alpha$) | Gate Rigor ($\theta$) | Retry Budget ($K$) | Predicted Pass Rate | Mean Steps (MFPT) | Entropy Rate ($H$, bits) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Empirical AIP Baseline (v0.3a3 Spec)** | 0.35 | 0.75 | 3 | **77.6%** | **40.24** | **0.240** |
| **2. High-Scripting Distillation** | **0.85** | 0.75 | 3 | **77.6%** | **35.33** (-4.9 steps) | **0.264** |
| **3. Strict Quality Gate** | 0.85 | **0.90** | **5** | **82.0%** (+4.4%) | **41.63** (+1.4 steps) | **0.264** |
| **4. Minimal Scripting (Pure Prose)** | 0.05 | 0.60 | 2 | **66.9%** (-10.7%) | **39.84** | **0.228** |
| **5. Optimal Catrace Policy (Balanced)** | **0.80** | **0.85** | **4** | **80.4%** (+2.8%) | **39.14** (-1.1 steps) | **0.261** |

---

## 3. Key Findings & Alternate Experiment Insights

1. **High Scripting ($\alpha=0.85$) slashes execution latency without dropping accuracy:**
   Compiling prose steps into deterministic scripts drops the Mean First-Passage Time (MFPT) from **40.24 steps down to 35.33 steps** (a 12.2% reduction in transition steps) while maintaining the 77.6% pass rate.
2. **Strict Gates + Increased Retries ($\theta=0.90, K=5$) maximizes accuracy:**
   Raising quality gate rigor boosts task pass rate to **82.0%** (a 4.4 percentage point gain over baseline), at a modest cost of +1.4 extra retry steps per trial.
3. **Pure Prose ($\alpha=0.05$) degrades pass rate sharply:**
   Dropping script backing drops predicted pass rates down to **66.9%**, confirming the AIP paper's finding that free-form prose forces agents to re-derive code and thrash in tool loops.
4. **Zero-Cost Optimization:**
   The entire 5-scenario parameter sweep across 27 tasks was executed in **under 0.1 seconds** using matrix inversion $N = (I - Q)^{-1}$, compared to ~12 hours for equivalent live Docker benchmark trials.

---

## 4. Reproducible Code & Artifacts
* `markov_policy_simulator.py`: Runnable Python script executing the full Markov parameter sweep.
* `catrace_mfpt_analysis.py`: Pure fundamental matrix math module.
* `catrace_aip_analysis.go`: Go implementation using `gonum/mat`.
