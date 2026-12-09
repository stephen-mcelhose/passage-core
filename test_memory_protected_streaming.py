import numpy as np
import pandas as pd

"""
test_memory_protected_streaming.py
----------------------------------
Empirical test verifying memory protection and macro metric fidelity during
streaming trace ingestion.

Compares:
1. Naive Unbounded Expansion: Every rare/transient error expands dense matrix N x N.
2. Memory-Protected (Catchment Binning + Tr(L)): Folds rare transient errors below
   threshold into S_Catchment while explicitly promoting high-frequency unseen states.
"""

np.random.seed(42)

standard_states = ["S0_Start", "S1_Exec_Loop", "S2_Quality_Gate", "S3_Pass", "S4_Fail"]
rare_unseen_states = [f"Err_Transient_{i}" for i in range(1, 15)]

# Generate 100 trial runs (~620 streaming transition events)
trace_events = []
for trial in range(100):
    trace_events.append(("S0_Start", "S1_Exec_Loop"))
    n_loops = np.random.randint(1, 4)
    curr = "S1_Exec_Loop"
    for _ in range(n_loops):
        rand = np.random.rand()
        if rand < 0.6:
            trace_events.append((curr, "S1_Exec_Loop"))
        elif rand < 0.85:
            # High-frequency unseen tool invocation (deserves explicit state promotion)
            trace_events.append((curr, "Tool_C_DataClean"))
            trace_events.append(("Tool_C_DataClean", "S1_Exec_Loop"))
        else:
            # Low-frequency rare transient errors (noise to be binned into S_Catchment)
            rare_st = np.random.choice(rare_unseen_states)
            trace_events.append((curr, rare_st))
            trace_events.append((rare_st, "S1_Exec_Loop"))
            
    trace_events.append(("S1_Exec_Loop", "S2_Quality_Gate"))
    if np.random.rand() < 0.75:
        trace_events.append(("S2_Quality_Gate", "S3_Pass"))
    else:
        trace_events.append(("S2_Quality_Gate", "S4_Fail"))

class NaiveStreamingMatrix:
    """Naive model: Expands dense matrix for every single unseen state."""
    def __init__(self):
        self.state_map = {}
        self.rev_map = []
        self.counts = np.zeros((0, 0), dtype=float)

    def process_event(self, from_st, to_st):
        for st in (from_st, to_st):
            if st not in self.state_map:
                idx = len(self.rev_map)
                self.state_map[st] = idx
                self.rev_map.append(str(st))
                new_counts = np.zeros((idx + 1, idx + 1), dtype=float)
                if idx > 0:
                    new_counts[:idx, :idx] = self.counts
                self.counts = new_counts

        i, j = self.state_map[from_st], self.state_map[to_st]
        self.counts[i, j] += 1.0

    def get_stochastic_matrix(self):
        row_sums = self.counts.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1.0
        return self.counts / row_sums

class MemoryProtectedStreamingMatrix:
    """
    Memory-Protected model:
    - Retains whitelist of explicit boundary states.
    - Low-frequency unseen states are routed to S_Catchment.
    - High-frequency unseen states crossing threshold are promoted to explicit states,
      re-indexing the existing count matrix without wiping history.
    """
    def __init__(self, explicit_whitelist, min_freq_threshold=15):
        self.whitelist = set(explicit_whitelist)
        self.min_freq_threshold = min_freq_threshold
        self.unseen_counts = {}
        self.explicit_promoted = set()
        
        self.rev_map = sorted([str(s) for s in self.whitelist]) + ["S_Catchment"]
        self.state_map = {st: i for i, st in enumerate(self.rev_map)}
        self.counts = np.zeros((len(self.rev_map), len(self.rev_map)), dtype=float)

    def promote_state(self, new_state):
        old_rev = list(self.rev_map)
        old_counts = self.counts.copy()
        
        self.explicit_promoted.add(str(new_state))
        self.rev_map = sorted([str(s) for s in self.whitelist.union(self.explicit_promoted)]) + ["S_Catchment"]
        self.state_map = {st: i for i, st in enumerate(self.rev_map)}
        
        new_dim = len(self.rev_map)
        new_counts = np.zeros((new_dim, new_dim), dtype=float)
        
        for i, old_st_i in enumerate(old_rev):
            new_i = self.state_map[old_st_i]
            for j, old_st_j in enumerate(old_rev):
                new_j = self.state_map[old_st_j]
                new_counts[new_i, new_j] += old_counts[i, j]
                
        self.counts = new_counts

    def process_event(self, from_st, to_st):
        for st in (from_st, to_st):
            if st not in self.whitelist and st not in self.explicit_promoted and st != "S_Catchment":
                self.unseen_counts[st] = self.unseen_counts.get(st, 0) + 1
                if self.unseen_counts[st] >= self.min_freq_threshold:
                    self.promote_state(st)

        mapped_from = str(from_st) if str(from_st) in self.state_map else "S_Catchment"
        mapped_to = str(to_st) if str(to_st) in self.state_map else "S_Catchment"

        i, j = self.state_map[mapped_from], self.state_map[mapped_to]
        self.counts[i, j] += 1.0

    def get_stochastic_matrix(self):
        row_sums = self.counts.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1.0
        return self.counts / row_sums

naive_model = NaiveStreamingMatrix()
protected_model = MemoryProtectedStreamingMatrix(explicit_whitelist=standard_states, min_freq_threshold=15)

for f, t in trace_events:
    naive_model.process_event(f, t)
    protected_model.process_event(f, t)

P_naive = naive_model.get_stochastic_matrix()
P_prot = protected_model.get_stochastic_matrix()

def compute_mfpt_pass_rate(P, rev_map, pass_st="S3_Pass", fail_st="S4_Fail", start_st="S0_Start"):
    start_idx_in_rev = rev_map.index(start_st)
    transient_indices = [i for i, st in enumerate(rev_map) if st not in (pass_st, fail_st)]
    absorbing_indices = [i for i, st in enumerate(rev_map) if st in (pass_st, fail_st)]
    
    start_trans_idx = transient_indices.index(start_idx_in_rev)
    
    Q = P[np.ix_(transient_indices, transient_indices)]
    R = P[np.ix_(transient_indices, absorbing_indices)]
    
    I = np.eye(len(transient_indices))
    N = np.linalg.inv(I - Q)
    mfpt = (N @ np.ones(len(transient_indices)))[start_trans_idx]
    B = N @ R
    pass_idx = [i for i, idx in enumerate(absorbing_indices) if rev_map[idx] == pass_st][0]
    pass_rate = B[start_trans_idx, pass_idx]
    return mfpt, pass_rate

mfpt_n, pass_n = compute_mfpt_pass_rate(P_naive, naive_model.rev_map)
mfpt_p, pass_p = compute_mfpt_pass_rate(P_prot, protected_model.rev_map)

print("\n==================================================================================")
print("  STREAMING MATRIX TRANSFORM TEST: NAIVE vs MEMORY-PROTECTED CATCHMENT MODEL  ")
print("==================================================================================")

results_summary = pd.DataFrame([
    {
        "Model Strategy": "1. Naive Unbounded Expansion",
        "Active Matrix States (N)": len(naive_model.rev_map),
        "Dense Matrix Elements": P_naive.size,
        "Memory Footprint (bytes)": P_naive.nbytes,
        "MFPT Steps (Start -> Exit)": f"{mfpt_n:.2f}",
        "Predicted Pass Rate": f"{pass_n:.1%}"
    },
    {
        "Model Strategy": "2. Memory-Protected (Catchment + Tr)",
        "Active Matrix States (N)": len(protected_model.rev_map),
        "Dense Matrix Elements": P_prot.size,
        "Memory Footprint (bytes)": P_prot.nbytes,
        "MFPT Steps (Start -> Exit)": f"{mfpt_p:.2f}",
        "Predicted Pass Rate": f"{pass_p:.1%}"
    }
])

print(results_summary.to_string(index=False))
print("\n--- Detailed State Space & Promotion Breakdown ---")
print(f"Naive Model Total States Discovered ({len(naive_model.rev_map)}): {naive_model.rev_map}")
print(f"Memory-Protected Active States ({len(protected_model.rev_map)}): {protected_model.rev_map}")
print(f"Explicitly Promoted Unseen States: {list(protected_model.explicit_promoted)}")
print(f"States Catchment-Binned: {len(protected_model.unseen_counts) - len(protected_model.explicit_promoted)} rare transient noise states folded into S_Catchment.")
print("==================================================================================")
