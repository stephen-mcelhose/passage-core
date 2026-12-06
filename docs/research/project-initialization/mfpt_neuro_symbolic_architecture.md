# Reference Architecture: MFPT-Optimized Neuro-Symbolic Knowledge Graphs

This reference document synthesizes the architectural paradigms, mathematical framework, and runtime operational mechanics required to build a neuro-symbolic knowledge graph optimized for **Mean First-Passage Time (MFPT)** using trace chains.

---

## 1. System Topology & Dual-Layer Architecture

The core design principle relies on decoupling the static data substrate from the dynamic behavioral reasoning path.

### Architectural Layers

| Layer | Component | Function / Purpose |
| :--- | :--- | :--- |
| **Static Substrate** | Graph Database (`relatedb` / `Neo4j`) | Stores the full knowledge base: invariant ontological concepts, entities, relations, evidence chunks, and raw episodic context blocks. |
| **Behavioral Model** | Markov Kernel (`catrace`) | A square, row-stochastic transition matrix estimated from *actual or replayed runtime trace sequences*, completely independent of the database schema layout. |
| **Governed Boundary** | Symbolic Backbone ($S$) | A dense, highly connected core of high-level abstract classes (e.g., ontological anchors) providing rapid, predictable routing superhighways. |
| **Exploratory Space** | Hidden Spokes ($B$) | Transient, fine-grained sensory context, raw neural vector hops, local execution steps, or fine-grained retrieval actions hanging off major backbone nodes. |

---

## 2. Core Mathematical Framework

Instead of forcing ergodicity via artificial teleportation constants (e.g., PageRank damping factor $lpha$), the system maps network compression directly to the **Trace operator** on discrete Markov states.

### The Trace Chain Equation
Given a parent transition matrix $P$ partitioned into an observed backbone subset $S$ and a hidden complement subset $B$, the induced or censored chain $P_S$ is exactly given by:

$$P_S = P_{SS} + P_{SB}(I - P_{BB})^{-1}P_{BS}$$

The term $P_{SB}(I - P_{BB})^{-1}P_{BS}$ aggregates the infinite sum of all returning excursions from the backbone, through the hidden spokes, and back to the backbone.

### The Fundamental Matrix ($N$)
The matrix component $N$ captures the expected dwell times inside the hidden spoke territory:

$$N = (I - P_{BB})^{-1} = I + P_{BB} + P_{BB}^2 + P_{BB}^3 + \dots$$

* **Interpretation:** The element $N_{ij}$ defines the exact expected number of visits to a transient hidden state $j$ before the system successfully strikes the observed backbone boundary again, assuming the excursion originated from hidden state $i$.

### Cognitive Black Holes (Non-Invertibility)
* If an agent enters a hidden spoke region and encounters an unhandled exception loop, hallucination cycle, or an absorbing failure basin, the process does not return to the backbone with probability one.
* Mathematically, the matrix $(I - P_{BB})$ becomes singular and **non-invertible**.
* This algebraic failure serves as an automated diagnostic trigger flagging structural traps or identifying the need for explicit terminal error states.

---

## 3. Runtime System Dynamics & Evolution

### The Stochastic Escape Hatch
To prevent topological blindness and maintain the neural network's ability to discover creative analogies or break outside rigid symbolic categories, boundaries are probabilistic rather than absolute.

* **Stochastic State Filter:** Rejects the standard hard `argmax` over vector similarities. Instead, it maps raw similarity scores to a probability distribution.
* **Excursion States:** When routing confidence is low (high entropy), the filter flips a weighted coin to drop the trace execution sequence into a typed, provisional **Excursion State** representing unresolved territory, rather than shoehorning it into an incorrect hub.

### Managing "Mega-Node" Congestion
A hub is highly accessible if its return time is ultra-short ($m(j,j) = 1/\pi(j)$), but hyper-popular hubs risk becoming vague, high-entropy routing bottlenecks. The system triggers an automated **Hierarchical Hub Decomposition** (splitting a broad hub into discrete sub-hubs) when a node exhibits:
1. **High Outgoing Entropy:** The output transition row distribution flattens out, meaning it loses predictive accuracy for the next step.
2. **High Semantic Heterogeneity:** High vector variance among the raw text embeddings of its attached spokes.
3. **High Backtracking Rates:** Transition logs reveal frequent downstream failures or loops back to the parent hub without touching validation gates.

### Two-Timescale Optimization Loop
* **Fast-Scale (Online):** Neural models continuously process stream sequences, appending fresh episodic context spokes into `relatedb` and pushing transition events to `stream.NewMonitor`. Real-time tracking calculates Jensen-Shannon Divergence (`DriftScore`) between fast-adapting and slow baseline behaviors over named backbone hubs.
* **Slow-Scale (Batch):** When the `DriftScore` crosses an alert threshold, the system runs `stream.AnalyzeAndSuggest`. This models single-row perturbations via a matrix inversion to pinpoint precisely which Hub-to-Hub transition coefficients should be modified to minimize task-specific, target-conditioned MFPT. These adjustments are executed inside the graph database via a Cypher transaction.
