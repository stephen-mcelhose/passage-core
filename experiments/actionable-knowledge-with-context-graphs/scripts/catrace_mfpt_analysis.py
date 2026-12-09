#!/usr/bin/env python3
"""
catrace_mfpt_analysis.py
------------------------
Python implementation of catrace-style Markov Chain modeling and Mean First-Passage
Time (MFPT) calculations applied to the Agent Instruction Protocol (AIP) SkillsBench dataset.

Dataset Source: AIP Paper (arXiv:2606.04781) & SkillsBench (27 tasks, 135 total trials)
Author: Generated for Actionable Knowledge with Context Graphs / catrace integration
"""

import numpy as np

def compute_catrace_mfpt(p_exit, pass_rate, fail_rate, timeout_rate, label="Baseline"):
    """
    Computes the fundamental matrix N = (I - Q)^-1, Mean First-Passage Time (MFPT),
    and terminal absorption probabilities for a 6-state Markov chain.

    States:
    0: Start
    1: Step_Execution (Agent reasoning & tool calls)
    2: Quality_Gate (Verifier / AIP Stage 6 gate)
    3: Pass (Absorbing)
    4: Fail (Absorbing)
    5: Timeout (Absorbing)
    """
    p_cont = 1.0 - p_exit

    # Q: Transient-to-Transient transition matrix (3x3: [S0, S1, S2])
    Q = np.array([
        [0.0, 1.0,    0.0   ],  # S0 -> S1 (Start to Execution)
        [0.0, p_cont, p_exit],  # S1 -> S1 (continue loop) or S1 -> S2 (gate)
        [0.0, 0.0,    0.0   ]   # S2 -> Terminal
    ])

    # R: Transient-to-Absorbing transition matrix (3x3: [Pass, Fail, Timeout])
    R = np.array([
        [0.0,          0.0,          0.0         ],  # S0
        [0.0,          0.0,          0.0         ],  # S1
        [pass_rate,    fail_rate,    timeout_rate]   # S2 -> Absorbing
    ])

    # Fundamental Matrix N = (I - Q)^(-1)
    I = np.eye(3)
    N = np.linalg.inv(I - Q)

    # MFPT (Expected steps from Start S0 to Terminal State)
    mfpt_steps = N @ np.ones(3)

    # Absorption Probabilities B = N * R
    B = N @ R

    return {
        "label": label,
        "Q": Q,
        "N": N,
        "mfpt_total": mfpt_steps[0],
        "mfpt_exec_loop": N[1, 1],
        "prob_pass": B[0, 0],
        "prob_fail": B[0, 1],
        "prob_timeout": B[0, 2]
    }

def main():
    print("================================================================")
    print("   CATRACE MARKOV CHAIN & MFPT ANALYSIS ON AIP BENCHMARK DATA  ")
    print("================================================================")

    # 1. Benchmark Empirical Parameters (135 trials; arXiv:2606.04781)
    # Note: 79/135 (58.5%) and 95/135 (70.4%) are non-zero reward rates (reward > 0, incl. partial credit);
    # the paper's strict pass rate (reward == 1.0) is 72/135 (53.3%) Human vs 91/135 (67.4%) AIP.
    human_model = compute_catrace_mfpt(
        p_exit=1.0/27.7, pass_rate=79/135, fail_rate=43/135, timeout_rate=13/135, label="Human Prose Baseline"
    )

    # AIP Graph Format: 25.6 avg tool calls, 70.4% non-zero reward, 21.5% fail, 8.1% timeout
    aip_model = compute_catrace_mfpt(
        p_exit=1.0/25.6, pass_rate=95/135, fail_rate=29/135, timeout_rate=11/135, label="AIP Compiled Skill Graph"
    )

    for m in [human_model, aip_model]:
        print(f"\n--- {m['label']} ---")
        print(f"Visits in Exec Loop (S1): {m['mfpt_exec_loop']:.2f} iterations")
        print(f"Total MFPT (Start -> Term): {m['mfpt_total']:.2f} steps")
        print(f"Terminal Absorption: Pass={m['prob_pass']:.1%}, Fail={m['prob_fail']:.1%}, Timeout={m['prob_timeout']:.1%}")

    # 2. Prose-Only Task Stratum (12 tasks / 60 trials)
    human_prose = compute_catrace_mfpt(1.0/35.2, 32/60, 17/60, 11/60, "Prose Tasks (Human Baseline)")
    aip_prose = compute_catrace_mfpt(1.0/28.4, 40/60, 11/60, 9/60, "Prose Tasks (AIP Graph Format)")

    print("\n----------------------------------------------------------------")
    print("PROSE-ONLY TASK STRATUM (12 Tasks / 60 Trials):")
    print(f"Human Baseline MFPT: {human_prose['mfpt_total']:.2f} steps | Pass Rate: {human_prose['prob_pass']:.1%}")
    print(f"AIP Graph Format MFPT: {aip_prose['mfpt_total']:.2f} steps | Pass Rate: {aip_prose['prob_pass']:.1%}")
    print("================================================================")

if __name__ == "__main__":
    main()
