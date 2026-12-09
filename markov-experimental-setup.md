# Markov Experimental Setup: Analytical Policy Simulation for Agent Skill Optimization

**Date:** December 8, 2026  
**Sources & Frameworks:**  
- Agent Instruction Protocol (AIP) Paper (arXiv:2606.04781) & SkillsBench Benchmark (27 tasks / 135 trials)
- `catrace`: Finite-state Markov models of autonomous-agent networks (`stephen-mcelhose/catrace`)
- Actionable Knowledge with Context Graphs (Neo4j / NAMS Architecture)

---

## 1. Executive Summary & One-Liner

> **"Here is an alternate policy optimization strategy using absorbing Markov chains to run simulated 'what-if' scenarios—predicting agent step counts (MFPT) and pass rates instantly without needing live LLM benchmark trials."**

---

## 2. Benchmark & Experimental Context

### Real-World Empirical Baseline (AIP Paper)
- **Problem:** Standard AI agents rely on free-form Markdown prose, forcing the model to repeatedly interpret instructions and re-derive code on every run, leading to high failure rates and execution thrashes.
- **Solution:** The **Agent Instruction Protocol (AIP)** compiles vague prose instructions into structured, schema-validated execution graphs (`SKILL.md` + Python script backing + typed input/output nodes).
- **Test Setup:** 27 real-world tasks across 8 domains evaluated over 5 independent trials per task (135 total trials) using Claude Sonnet in Docker sandboxes.
- **Empirical Results:** Compiling prose into graphs raised mean task reward from **0.599 to 0.705** ($p = 0.0107$, statistically significant) and pass rates from **53.3% to 67.4%**, cutting wall-clock execution time on prose-heavy tasks by ~3 minutes per trial.

---

## 3. Analytical Policy Simulation Setup (The `catrace` Model)

Running 135 live LLM trials in sandboxes takes ~12 hours and thousands of API calls. To evaluate alternative skill graph policies instantly, we constructed a **4-State Absorbing Markov Process**:

$$\text{State 0 (Start)} \longrightarrow \text{State 1 (Execution Loop)} \longrightarrow \text{State 2 (Quality Gate)} \longrightarrow \text{State 3 (Terminal Pass/Fail/Timeout)}$$

### Construction of the "What-If" Simulation Data

1. **Empirical Anchor Data:**  
   Empirical parameters extracted directly from the paper's 135 benchmark trials (average tool calls: 27.7 human baseline vs. 25.6 AIP graph; pass rates: 58.5% human baseline vs. 70.4% AIP graph).
2. **The 3 Policy Control Dials:**
   - **Scripting Ratio ($\alpha \in [0, 1]$):** Fraction of procedural steps offloaded from LLM reasoning to deterministic Python code. Higher $\alpha$ increases the exit rate from the execution loop to the quality gate.
   - **Gate Rigor ($\theta \in [0.5, 1.0]$):** Strictness threshold for Stage 6 Grounding ($\ge 0.90$) and Coherence ($\ge 0.60$) verifiers. Stricter gates raise single-pass precision but increase retry probability.
   - **Retry Budget ($K \in [1, 5]$):** Maximum permitted retries at the Quality Gate before absorbing into terminal failure.
3. **The Matrix Math Engine ($N = (I - Q)^{-1}$):**  
   Transition probabilities are assembled into a sub-stochastic transient matrix $Q$. Solving the fundamental matrix $N = (I - Q)^{-1}$ yields the **Mean First-Passage Time (MFPT)** step count and terminal absorption probabilities $B = N \cdot R$ in under 0.1 seconds.

---

## 4. Simulated Policy Parameter Sweep Results

| Policy Scenario | Scripting Ratio ($\alpha$) | Gate Rigor ($\theta$) | Retry Budget ($K$) | Predicted Pass Rate | Mean Steps (MFPT) | Execution Entropy ($H$, bits) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Empirical AIP Baseline (v0.3a3 Spec)** | 0.35 | 0.75 | 3 | **77.6%** | **40.24** | **0.240** |
| **2. High-Scripting Distillation** | **0.85** | 0.75 | 3 | **77.6%** | **35.33** (-12.2% steps) | **0.264** |
| **3. Strict Quality Gate + High Retries** | 0.85 | **0.90** | **5** | **82.0%** (+4.4% pass) | **41.63** (+1.4 steps) | **0.264** |
| **4. Minimal Scripting (Pure Prose)** | 0.05 | 0.60 | 2 | **66.9%** (-10.7% pass) | **39.84** | **0.228** |
| **5. Optimal Catrace Policy (Balanced)** | **0.80** | **0.85** | **4** | **80.4%** (+2.8% pass) | **39.14** (-1.1 steps) | **0.261** |

---

## 5. Key Experimental Takeaways

- **Latency Reduction:** Increasing the scripting ratio ($\alpha = 0.85$) slashes MFPT by **4.9 steps (12.2% faster)** without reducing accuracy.
- **Accuracy Optimization:** Combining strict quality gates ($\theta = 0.90$) with an expanded retry budget ($K = 5$) pushes task pass rates to **82.0%**.
- **Zero-Cost Iteration:** The analytical simulation runs in under 0.1s, allowing policy exploration prior to running expensive live LLM trials.

---

## 6. Associated Code Artifacts
- `markov_policy_simulator.py`: Python script executing the 4-state Markov parameter sweep.
- `catrace_aip_analysis.go`: Go implementation using `catrace` and `gonum/mat`.
- `catrace_mfpt_analysis.py`: Fundamental matrix calculation script.
