import numpy as np
import pandas as pd

"""
markov_policy_simulator.py
--------------------------
A complete Markov Policy Simulator combining AIP SkillsBench task parameters with catrace Markov Chain analysis.

This simulator models how changing skill architecture policies (Scripting Ratio alpha, Gate Rigor theta, Retry Budget K):
1. Alters expected completion steps (MFPT)
2. Shifts terminal pass/fail/timeout probabilities
3. Changes transition entropy rate (execution predictability)
"""

# Load baseline empirical data from AIP paper across 27 tasks
tasks_data = [
    ("3d-scan-calc", "script-heavy", "light", 1.00, 85, 1.00, 82),
    ("adaptive-cruise-control", "prose-only", "heavy", 0.20, 970, 0.40, 1112),
    ("bike-rebalance", "prose-only", "heavy", 0.40, 991, 0.60, 878),
    ("civ6-adjacency-optimizer", "script-heavy", "heavy", 0.00, 1551, 0.00, 1647),
    ("court-form-filling", "mixed", "light", 0.80, 202, 1.00, 200),
    ("dapt-intrusion-detection", "mixed", "light", 0.40, 270, 1.00, 122),
    ("data-to-d3", "script-heavy", "heavy", 0.40, 502, 0.40, 572),
    ("dialogue-parser", "script-heavy", "heavy", 0.80, 229, 0.83, 243),
    ("energy-market-pricing", "mixed", "heavy", 0.60, 547, 0.80, 1058),
    ("energy-unit-commitment", "prose-only", "heavy", 0.00, 943, 0.00, 927),
    ("enterprise-information-search", "prose-only", "light", 0.00, 212, 0.00, 225),
    ("exoplanet-detection-period", "prose-only", "light", 0.60, 665, 1.00, 729),
    ("fix-build-google-auto", "prose-only", "light", 0.20, 1490, 0.20, 1060),
    ("grid-dispatch-operator", "mixed", "heavy", 1.00, 234, 1.00, 265),
    ("jax-computing-basics", "mixed", "heavy", 0.80, 160, 1.00, 69),
    ("mars-clouds-clustering", "prose-only", "heavy", 0.60, 3005, 1.00, 1700),
    ("offer-letter-generator", "prose-only", "light", 1.00, 92, 1.00, 82),
    ("parallel-tfidf-search", "prose-only", "heavy", 1.00, 436, 0.80, 408),
    ("powerlifting-coef-calc", "mixed", "light", 1.00, 204, 1.00, 82),
    ("protein-expression-analysis", "mixed", "light", 1.00, 242, 1.00, 247),
    ("sec-financial-report", "script-heavy", "light", 0.60, 265, 1.00, 170),
    ("spring-boot-jakarta-migration", "prose-only", "light", 1.00, 460, 1.00, 411),
    ("suricata-custom-exfil", "mixed", "heavy", 0.20, 229, 0.00, 243),
    ("travel-planning", "script-heavy", "light", 0.00, 252, 0.00, 333),
    ("crystallographic-wyckoff", "mixed", "light", 0.89, 191, 1.00, 83),
    ("drone-planning-control", "prose-only", "heavy", 0.67, 1279, 1.00, 734),
    ("earthquake-plate-calculation", "prose-only", "light", 1.00, 85, 1.00, 81)
]

df = pd.DataFrame(tasks_data, columns=["task", "structure_class", "impl_class", "human_r", "human_wall", "aip_r", "aip_wall"])

def run_markov_policy_experiment(alpha_scripting, gate_rigor, max_retries):
    """
    Evaluates a policy across all 27 SkillsBench tasks using catrace Markov fundamental matrix calculations.

    - alpha_scripting (0.0 to 1.0): Portion of skill nodes converted to deterministic scripts.
    - gate_rigor (0.5 to 1.0): Threshold for Stage 6 Grounding/Coherence quality gates.
    - max_retries (1 to 5): Maximum retry loops allowed before absorbing failure.
    """
    total_pass = 0.0
    total_steps = 0.0
    total_entropy = 0.0

    for idx, row in df.iterrows():
        base_reward = row["aip_r"]
        s_class = row["structure_class"]

        # 1. Base exit rate from reasoning loop to quality gate
        if s_class == "prose-only":
            p_loop_exit = 1.0 / (35.2 * (1.0 - 0.3 * alpha_scripting))
        elif s_class == "mixed":
            p_loop_exit = 1.0 / (25.3 * (1.0 - 0.2 * alpha_scripting))
        else: # script-heavy
            p_loop_exit = 1.0 / (20.1 * (1.0 - 0.1 * alpha_scripting))

        p_loop_cont = 1.0 - p_loop_exit

        # 2. Gate probabilities
        # Higher gate rigor increases single-pass precision but increases retry probability on initial attempt
        single_pass_p = min(0.98, max(0.05, base_reward * (gate_rigor / 0.75)))
        retry_p = (1.0 - single_pass_p) * (1.0 - 1.0 / max_retries)
        fail_p = 1.0 - single_pass_p - retry_p

        # 3. Construct 4-State Markov Kernel:
        # Transient States: S0 (Start), S1 (Execution Loop), S2 (Quality Gate)
        # Absorbing States: S3 (Pass/Fail/Timeout)
        Q = np.array([
            [0.0, 1.0,         0.0],       # S0 -> S1
            [0.0, p_loop_cont, p_loop_exit], # S1 -> S1 or S2
            [0.0, retry_p,     0.0]        # S2 -> S1 (retry loop) or Terminal
        ])

        R = np.array([
            [0.0, 0.0],
            [0.0, 0.0],
            [single_pass_p, fail_p]
        ])

        # Fundamental Matrix N = (I - Q)^-1
        I = np.eye(3)
        N = np.linalg.inv(I - Q)
        mfpt = (N @ np.ones(3))[0]
        B = N @ R

        # Entropy Rate H = - sum P_ij log2 P_ij
        h_val = - (p_loop_cont * np.log2(p_loop_cont + 1e-12) + p_loop_exit * np.log2(p_loop_exit + 1e-12))

        total_pass += B[0, 0]
        total_steps += mfpt
        total_entropy += h_val

    n_tasks = len(df)
    return {
        "mean_predicted_pass_rate": total_pass / n_tasks,
        "mean_mfpt_steps": total_steps / n_tasks,
        "mean_entropy_bits": total_entropy / n_tasks
    }

policy_configs = [
    ("1. Empirical AIP Baseline (v0.3a3 Spec)", 0.35, 0.75, 3),
    ("2. High-Scripting Distillation (alpha=0.85)", 0.85, 0.75, 3),
    ("3. Strict Quality Gate (theta=0.90, retries=5)", 0.85, 0.90, 5),
    ("4. Minimal Scripting / Pure Prose (alpha=0.05)", 0.05, 0.60, 2),
    ("5. Optimal Catrace Policy (alpha=0.80, theta=0.85, retries=4)", 0.80, 0.85, 4),
]

if __name__ == "__main__":
    print("==================================================================================")
    print("  CATRACE MARKOV POLICY SIMULATION: OPTIMIZING AGENT SKILL GRAPH POLICIES  ")
    print("==================================================================================")

    table_rows = []
    for name, alpha, theta, retries in policy_configs:
        res = run_markov_policy_experiment(alpha, theta, retries)
        table_rows.append({
            "Policy Experiment": name,
            "Predicted Pass Rate": f"{res['mean_predicted_pass_rate']:.1%}",
            "Mean Steps (MFPT)": f"{res['mean_mfpt_steps']:.2f}",
            "Entropy Rate (bits)": f"{res['mean_entropy_bits']:.3f}"
        })

    res_table = pd.DataFrame(table_rows)
    print(res_table.to_string(index=False))
