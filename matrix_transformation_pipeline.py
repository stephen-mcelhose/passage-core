import numpy as np
import pandas as pd

"""
matrix_transformation_pipeline.py
---------------------------------
Demonstrates catrace Matrix Transformation Pipeline:
1. Full 6x6 Matrix with Internal (B) and Boundary (S) States
2. Schur Complement / Trace Chain Collapse: Tr(L) = L_SS + L_SB (I - L_BB)^-1 L_BS
3. Dynamic State Expansion (Streaming Discovery of Tool C)
4. Tiered State Expansion for Context Window Decay Modeling
"""

def compute_trace_chain(L_SS, L_SB, L_BS, L_BB):
    """
    Computes catrace Trace Chain collapse: Tr(L) = L_SS + L_SB * (I - L_BB)^-1 * L_BS
    Projects internal state complexity down to boundary transitions.
    """
    I = np.eye(L_BB.shape[0])
    N_internal = np.linalg.inv(I - L_BB)
    Tr_L = L_SS + L_SB @ N_internal @ L_BS
    return Tr_L, N_internal

def main():
    print("================================================================================")
    print("  CATRACE MATRIX TRANSFORMATION PIPELINE & TRACE CHAIN DEMONSTRATION  ")
    print("================================================================================")

    # 1. Full System: 6 States
    # Boundary (S): S0 (Start), S3 (Quality Gate), S4 (Pass), S5 (Fail)
    # Internal (B): S1 (Tool Execution A), S2 (Tool Execution B)
    
    # Block Matrices
    # Boundary-to-Boundary (L_SS: 4x4)
    L_SS = np.array([
        [0.0, 0.0, 0.0, 0.0],  # S0
        [0.0, 0.0, 0.70, 0.30], # S3 (Quality Gate -> Pass/Fail)
        [0.0, 0.0, 1.0, 0.0],  # S4 (Pass - absorbing)
        [0.0, 0.0, 0.0, 1.0]   # S5 (Fail - absorbing)
    ])

    # Boundary-to-Internal (L_SB: 4x2)
    L_SB = np.array([
        [0.8, 0.2],  # S0 -> S1 (80%), S2 (20%)
        [0.0, 0.0],  # S3
        [0.0, 0.0],  # S4
        [0.0, 0.0]   # S5
    ])

    # Internal-to-Boundary (L_BS: 2x4)
    L_BS = np.array([
        [0.0, 0.35, 0.0, 0.0],  # S1 -> S3 (Quality Gate: 35%)
        [0.0, 0.40, 0.0, 0.0]   # S2 -> S3 (Quality Gate: 40%)
    ])

    # Internal-to-Internal (L_BB: 2x2)
    L_BB = np.array([
        [0.50, 0.15],  # S1 -> S1 (50%), S2 (15%)
        [0.20, 0.40]   # S2 -> S1 (20%), S2 (40%)
    ])

    print("\n1. COMPUTING TRACE CHAIN COLLAPSE Tr(L)...")
    Tr_L, N_internal = compute_trace_chain(L_SS, L_SB, L_BS, L_BB)
    
    print("Internal State Fundamental Matrix N_internal = (I - L_BB)^-1:")
    print(np.round(N_internal, 3))

    print("\nEffective Boundary Matrix Tr(L) [Boundary States: S0, S3, S4, S5]:")
    print(np.round(Tr_L, 4))
    print(f"Direct Boundary Transition Probability (S0 -> S3 Quality Gate): {Tr_L[0, 1]:.4f}")

    # 2. Dynamic State Expansion (New Tool Discovery during Streaming)
    print("\n2. DYNAMIC STATE EXPANSION (Streaming Discovery of Tool C)...")
    # Expanding L_BB from 2x2 to 3x3
    L_BB_expanded = np.array([
        [0.45, 0.15, 0.05],
        [0.20, 0.35, 0.05],
        [0.10, 0.10, 0.40]
    ])
    L_SB_expanded = np.array([
        [0.75, 0.18, 0.07],
        [0.0,  0.0,  0.0],
        [0.0,  0.0,  0.0],
        [0.0,  0.0,  0.0]
    ])
    L_BS_expanded = np.array([
        [0.0, 0.35, 0.0, 0.0],
        [0.0, 0.40, 0.0, 0.0],
        [0.0, 0.40, 0.0, 0.0]
    ])

    Tr_L_exp, _ = compute_trace_chain(L_SS, L_SB_expanded, L_BS_expanded, L_BB_expanded)
    print("Expanded Boundary Transition (S0 -> S3 Quality Gate):", f"{Tr_L_exp[0, 1]:.4f}")

    # 3. Context Window Decay Modeling via Tiered State Expansion
    print("\n3. TIERED STATE EXPANSION (Modeling Context Decay over Retries)...")
    # Attempt 1 -> Attempt 2 -> Attempt 3 with escalating failure probability
    # Transient: S0(Start), S1(Attempt 1), S2(Attempt 2), S3(Attempt 3)
    # Absorbing: Pass, Fail
    Q_tiered = np.array([
        [0.0, 1.0, 0.0, 0.0],  # Start -> Attempt 1
        [0.0, 0.0, 0.35, 0.0], # Attempt 1 -> Attempt 2 (35% retry)
        [0.0, 0.0, 0.0, 0.50], # Attempt 2 -> Attempt 3 (50% retry due to context rot)
        [0.0, 0.0, 0.0, 0.0]   # Attempt 3 -> Terminate
    ])
    R_tiered = np.array([
        [0.0, 0.0],
        [0.55, 0.10], # Attempt 1: 55% Pass, 10% Fail
        [0.35, 0.15], # Attempt 2: 35% Pass, 15% Fail (Context decay)
        [0.20, 0.80]  # Attempt 3: 20% Pass, 80% Fail (Severely decayed)
    ])

    N_tiered = np.linalg.inv(np.eye(4) - Q_tiered)
    mfpt_tiered = (N_tiered @ np.ones(4))[0]
    B_tiered = N_tiered @ R_tiered

    print(f"Tiered MFPT Expected Steps: {mfpt_tiered:.2f}")
    print(f"Tiered Absorbing Probabilities -> Pass: {B_tiered[0,0]:.1%}, Fail: {B_tiered[0,1]:.1%}")

if __name__ == "__main__":
    main()
