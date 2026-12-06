# Neuro-Symbolic Graph Architecture Glossary

A comprehensive reference for structural concepts, mathematical operations, and system behaviors in transition-optimized agent systems.

---

## 1. System Topology & Artifacts

### Behavioral Model
The dynamic representation of an agent's reasoning pathways, built strictly by instrumentation of real execution sequences. It captures how the system actually jumps between state abstractions rather than representing a static database schema.
* *See also:* [Markov Kernel](#markov-kernel), [Static Substrate](#static-substrate).

### Governed Boundary (Symbolic Backbone)
The compact, highly connected core subset of states ($S$) representing abstract classes, invariant symbols, or validation gates. It functions as a routing superhighway designed to dramatically shorten hitting times between distant conceptual neighborhoods.
* *See also:* [Hidden Spokes](#hidden-spokes), [Mean First-Passage Time (MFPT)](#mean-first-passage-time-mfpt).

### Hidden Spokes
The peripheral, fine-grained state space ($B$) containing episodic memories, tool calls, localized neural search vectors, or sensory context. These nodes attach to major backbone hubs and are abstracted away during global routing analysis.
* *See also:* [Excursion State](#excursion-state), [Governed Boundary (Symbolic Backbone)](#governed-boundary-symbolic-backbone).

### Static Substrate
The structural database layer (such as an embedded graph database or relational store) that maps persistent knowledge links, entity pairs, and metadata. It provides the physical routing possibilities that the behavioral agent traverses.
* *See also:* [Behavioral Model](#behavioral-model).

---

## 2. Mathematical Operations & Matrices

### Cognitive Black Hole
An algebraic failure condition occurring when a subchain of hidden states contains an absorbing loop or trap with zero probability of escape back to the backbone. Mathematically, this causes the matrix $(I - P_{BB})$ to become singular, crashing the matrix inversion step and flagging a critical routing defect.
* *See also:* [Fundamental Matrix](#fundamental-matrix), [Trace Chain Operator](#trace-chain-operator).

### Fundamental Matrix
An algebraic matrix, denoted as $N = (I - P_{BB})^{-1}$, computed over the hidden spoke space. Each entry represents the expected number of steps the agent spends in a specific hidden state before returning to the observed backbone. It serves as a mathematical sponge that measures execution dwell time.
* *See also:* [Cognitive Black Hole](#cognitive-black-hole), [Trace Chain Operator](#trace-chain-operator).

### Jensen-Shannon Divergence (JSD)
A bounded statistical measure used to calculate the behavioral distance between two transition probability distributions. In streaming monitors, it compares a fast-adapting live estimator against a slow-adapting baseline to compute a structural drift score.
* *See also:* [Mean First-Passage Time (MFPT)](#mean-first-passage-time-mfpt).

### Mean First-Passage Time (MFPT)
The expected number of operational steps required for a stochastic transition process to travel from a starting state to a specific target state for the first time. It tracks global operational routing efficiency rather than simple static path distance.
* *See also:* [Jensen-Shannon Divergence (JSD)](#jensen-shannon-divergence-jsd).

### Trace Chain Operator
A mathematical contraction that reduces a massive transition matrix down to an effective matrix over a subset of kept states ($S$). It integrates out all hidden excursions via the formula $P_S = P_{SS} + P_{SB}(I - P_{BB})^{-1}P_{BS}$, preserving the full statistical impact of the hidden states without explicitly modeling them.
* *See also:* [Fundamental Matrix](#fundamental-matrix).

---

## 3. Runtime Mechanisms & Evolution

### Hierarchical Hub Decomposition
The structural splitting of a heavily congested backbone node into an explicit hierarchy of distinct sub-hubs. This operation is triggered when a single hub accumulates too much traffic, flattens its transition probabilities, and degrades into an ambiguous routing bottleneck.
* *See also:* [Governed Boundary (Symbolic Backbone)](#governed-boundary-symbolic-backbone).

### Excursion State
A temporary, provisional state outside the defined backbone rules. The system writes this state into its trajectory when the neural engine deliberately breaks out of the rigid network topology to perform non-linear exploration or discover new analogies.
* *See also:* [Hidden Spokes](#hidden-spokes), [Stochastic State Filter](#stochastic-state-filter).

### Stochastic State Filter
A probabilistic boundary gate that maps vector similarity scores to a soft distribution instead of using a rigid maximum-match criteria. If the matching confidence for existing hubs drops below a safe threshold, the gate triggers a stochastic escape hatch, routing the trace into an exploratory excursion state.
* *See also:* [Excursion State](#excursion-state).