// Package main provides a catrace Markov model analysis of the Agent Instruction Protocol (AIP) benchmark dataset.
//
// Author: Actionable Knowledge with Context Graphs / catrace integration
// Dataset Source: AIP Paper (arXiv:2606.04781) & SkillsBench (27 tasks, 135 total trials)

package main

import (
	"fmt"
	"log"

	"github.com/stephen-mcelhose/catrace"
	"gonum.org/v1/gonum/mat"
)

// AIPBenchmarkModel holds transition parameters and computed catrace properties for a benchmark cohort.
type AIPBenchmarkModel struct {
	Name         string
	AvgToolCalls float64
	PassRate     float64
	FailRate     float64
	TimeoutRate  float64
	StateNames   []string
	Kernel       *catrace.Kernel
}

func NewAIPBenchmarkModel(name string, avgToolCalls, passRate, failRate, timeoutRate float64) (*AIPBenchmarkModel, error) {
	stateNames := []string{
		"Start",
		"Step_Execution",
		"Quality_Gate",
		"Pass",
		"Fail",
		"Timeout",
	}

	pExit := 1.0 / avgToolCalls
	pCont := 1.0 - pExit

	// 6x6 Transition matrix kernel:
	// States: 0:Start, 1:Step_Execution, 2:Quality_Gate, 3:Pass, 4:Fail, 5:Timeout
	matrixData := []float64{
		0.0, 1.0, 0.0, 0.0, 0.0, 0.0, // Start -> Step_Execution
		0.0, pCont, pExit, 0.0, 0.0, 0.0, // Step_Execution loop or Quality_Gate
		0.0, 0.0, 0.0, passRate, failRate, timeoutRate, // Quality_Gate -> Absorbing states
		0.0, 0.0, 0.0, 1.0, 0.0, 0.0, // Pass (absorbing)
		0.0, 0.0, 0.0, 0.0, 1.0, 0.0, // Fail (absorbing)
		0.0, 0.0, 0.0, 0.0, 0.0, 1.0, // Timeout (absorbing)
	}

	dense := mat.NewDense(6, 6, matrixData)
	kernel, err := catrace.NewKernel(dense, stateNames)
	if err != nil {
		return nil, fmt.Errorf("failed to create catrace kernel: %w", err)
	}

	return &AIPBenchmarkModel{
		Name:         name,
		AvgToolCalls: avgToolCalls,
		PassRate:     passRate,
		FailRate:     failRate,
		TimeoutRate:  timeoutRate,
		StateNames:   stateNames,
		Kernel:       kernel,
	}, nil
}

// AbsorbingMFPT computes the expected number of visits to transient states (N = (I - Q)^-1)
// and total Mean First-Passage Time (MFPT) from startState to absorption.
// Note: catrace.Kernel.MeanFirstPassage(i, j) targets a single state j and becomes singular
// when other absorbing states are present, so absorbing-chain MFPT solves over transient states only.
func (m *AIPBenchmarkModel) AbsorbingMFPT(startState int) (execVisits, totalSteps float64, err error) {
	decomp, err := m.Kernel.Classes(1e-9)
	if err != nil {
		return 0, 0, fmt.Errorf("class decomposition failed: %w", err)
	}
	transient := decomp.Transient
	t := len(transient)
	if t == 0 {
		return 0, 0, fmt.Errorf("no transient states in kernel")
	}

	pos := make(map[int]int, t)
	for i, s := range transient {
		pos[s] = i
	}
	startPos, ok := pos[startState]
	if !ok {
		return 0, 0, fmt.Errorf("start state %d is not transient", startState)
	}

	IminusQ := mat.NewDense(t, t, nil)
	for r, sr := range transient {
		for c, sc := range transient {
			v := -m.Kernel.P.At(sr, sc)
			if r == c {
				v += 1.0
			}
			IminusQ.Set(r, c, v)
		}
	}

	var N mat.Dense
	if err := N.Inverse(IminusQ); err != nil {
		return 0, 0, fmt.Errorf("fundamental matrix inversion failed: %w", err)
	}

	for c := 0; c < t; c++ {
		totalSteps += N.At(startPos, c)
	}
	if execPos, ok := pos[1]; ok {
		execVisits = N.At(startPos, execPos)
	}
	return execVisits, totalSteps, nil
}

func main() {
	fmt.Println("=================================================================")
	fmt.Println("   CATRACE MARKOV MODELING: AGENT INSTRUCTION PROTOCOL (AIP)     ")
	fmt.Println("=================================================================")

	// 1. Benchmark Empirical Parameters (135 total trials across 27 tasks; arXiv:2606.04781)
	// Note: 79/135 (58.5%) and 95/135 (70.4%) are non-zero reward rates (reward > 0, incl. partial credit);
	// the paper's strict pass rate (reward == 1.0) is 72/135 (53.3%) Human vs 91/135 (67.4%) AIP.
	humanModel, err := NewAIPBenchmarkModel("Human-Curated Prose Baseline", 27.7, 79.0/135.0, 43.0/135.0, 13.0/135.0)
	if err != nil {
		log.Fatalf("Error constructing human model: %v", err)
	}

	aipModel, err := NewAIPBenchmarkModel("AIP Compiled Skill Graph", 25.6, 95.0/135.0, 29.0/135.0, 11.0/135.0)
	if err != nil {
		log.Fatalf("Error constructing AIP model: %v", err)
	}

	// 2. Compute Fundamental Matrix N = (I - Q)^-1 and MFPT to Absorption
	humanVisits, mfptHuman, err := humanModel.AbsorbingMFPT(0)
	if err != nil {
		log.Fatalf("MFPT calculation failed for human model: %v", err)
	}

	aipVisits, mfptAIP, err := aipModel.AbsorbingMFPT(0)
	if err != nil {
		log.Fatalf("MFPT calculation failed for AIP model: %v", err)
	}

	fmt.Printf("\n--- 1. OVERALL BENCHMARK (27 Tasks / 135 Trials) ---\n")
	fmt.Printf("[%s]\n", humanModel.Name)
	fmt.Printf("  Avg Tool Calls: %.1f (Expected Exec Loop Visits: %.2f)\n", humanModel.AvgToolCalls, humanVisits)
	fmt.Printf("  Total MFPT (Start -> Absorption): %.2f steps\n", mfptHuman)
	fmt.Printf("  Terminal Absorptions: Pass=%.1f%%, Fail=%.1f%%, Timeout=%.1f%%\n\n",
		humanModel.PassRate*100, humanModel.FailRate*100, humanModel.TimeoutRate*100)

	fmt.Printf("[%s]\n", aipModel.Name)
	fmt.Printf("  Avg Tool Calls: %.1f (Expected Exec Loop Visits: %.2f)\n", aipModel.AvgToolCalls, aipVisits)
	fmt.Printf("  Total MFPT (Start -> Absorption): %.2f steps\n", mfptAIP)
	fmt.Printf("  Terminal Absorptions: Pass=%.1f%%, Fail=%.1f%%, Timeout=%.1f%%\n",
		aipModel.PassRate*100, aipModel.FailRate*100, aipModel.TimeoutRate*100)

	// 3. Prose-Only Task Sub-Cohort (12 tasks / 60 trials)
	humanProse, err := NewAIPBenchmarkModel("Prose Tasks Baseline", 35.2, 32.0/60.0, 17.0/60.0, 11.0/60.0)
	if err != nil {
		log.Fatalf("Error constructing human prose model: %v", err)
	}
	aipProse, err := NewAIPBenchmarkModel("Prose Tasks AIP Graph", 28.4, 40.0/60.0, 11.0/60.0, 9.0/60.0)
	if err != nil {
		log.Fatalf("Error constructing AIP prose model: %v", err)
	}

	_, mfptHumanProse, err := humanProse.AbsorbingMFPT(0)
	if err != nil {
		log.Fatalf("MFPT calculation failed for human prose model: %v", err)
	}
	_, mfptAIPProse, err := aipProse.AbsorbingMFPT(0)
	if err != nil {
		log.Fatalf("MFPT calculation failed for AIP prose model: %v", err)
	}

	fmt.Printf("\n--- 2. PROSE-ONLY TASK COHORT (12 Tasks / 60 Trials) ---\n")
	fmt.Printf("  Human Baseline Total MFPT: %.2f steps (Pass: %.1f%%)\n", mfptHumanProse, humanProse.PassRate*100)
	fmt.Printf("  AIP Graph Format Total MFPT: %.2f steps (Pass: %.1f%%)\n", mfptAIPProse, aipProse.PassRate*100)
	fmt.Println("=================================================================")
}
