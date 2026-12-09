// Package main demonstrates ingesting adapted JSONL telemetry into catrace/stream,
// building an un-damped *catrace.Kernel, computing Kernel.Trace, and running AnalyzeAndSuggest.
package main

import (
	"fmt"
	"log"
	"os"

	"github.com/stephen-mcelhose/catrace/stream"
)

func main() {
	if len(os.Args) < 2 {
		log.Fatalf("usage: go run stream_adapter_demo.go <adapted_events.jsonl>")
	}
	f, err := os.Open(os.Args[1])
	if err != nil {
		log.Fatalf("open %s: %v", os.Args[1], err)
	}
	defer f.Close()

	est := stream.NewEstimator(0) // halfLife <= 0: raw counts
	observed, skipped, err := stream.IngestJSONL(f, func(state string) {
		est.ObserveNext(state)
		if state == "terminal:pass" || state == "terminal:fail" {
			est.ResetSequence()
		}
	})
	if err != nil {
		log.Fatalf("ingest failed: %v", err)
	}
	fmt.Printf("Ingested: observed=%d skipped=%d\n", observed, skipped)

	k, err := est.Kernel()
	if err != nil {
		log.Fatalf("build kernel: %v", err)
	}
	if err := k.Validate(1e-9); err != nil {
		log.Fatalf("validate kernel: %v", err)
	}
	classes, err := k.Classes(1e-12)
	if err != nil {
		log.Fatalf("classes: %v", err)
	}
	fmt.Printf("Kernel states (%d): %v\n", k.NumStates(), k.StateNames)
	fmt.Printf("Classes: transient=%v recurrent=%v\n", classes.Transient, classes.Recurrent)

	// Project out hidden tool_call states onto boundary states {start, quality_gate:*, terminal:*}.
	var boundary []int
	for i, name := range k.StateNames {
		if name != "tool_call:ok" && name != "tool_call:error" {
			boundary = append(boundary, i)
		}
	}
	tr, err := k.Trace(boundary, 1e-9)
	if err != nil {
		log.Fatalf("trace: %v", err)
	}
	ok, err := tr.IsTraceOf(k, boundary, 1e-9)
	if err != nil || !ok {
		log.Fatalf("IsTraceOf failed: ok=%v err=%v", ok, err)
	}
	fmt.Printf("Trace boundary states (%d): %v (IsTraceOf=%v)\n", tr.NumStates(), tr.StateNames, ok)

	report, err := stream.AnalyzeAndSuggest(tr, stream.SuggestConfig{
		TargetState: "terminal:pass",
		Epsilon:     0.10,
		TopK:        3,
	})
	if err != nil {
		log.Fatalf("analyze: %v", err)
	}
	fmt.Printf("AnalyzeAndSuggest: baseline_mfpt=%.2f entropy_rate=%.4f bits suggestions=%d\n",
		report.BaselineMFPT, report.EntropyRate, len(report.Suggestions))
}
