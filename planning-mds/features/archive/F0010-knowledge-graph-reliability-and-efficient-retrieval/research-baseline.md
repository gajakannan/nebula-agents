# F0010 research baseline and evidence limits

## Origin and snapshots

The feature follows the operator's November 30–December 2 review of development KG value and token economics. Reviewed snapshots: framework 840e724, Brain 270c521, CRM 8495de4. Two workspace reports supplied findings; those external workspace paths are not release dependencies. This file preserves the actionable baseline in the framework repository.

## Verified mechanisms and defects

- The source-shard compiler and reproducibility checks work in both consumers. Deterministic regeneration is local computation, not model-authored output.
- Planning/implementation already query the graph. Targeted grep for literals, configuration and verification remains useful; a raw ratio of all searches to graph queries does not measure failed adoption.
- Brain had 46 bound TypeScript files but zero TypeScript symbols. Its F0021 extraction output says the extractor was unavailable while validation passed. Content-only caches retain empty failed extraction and can retain old node ownership after a binding move. Framework SubprocessExtractor.extract and run_extractor have the same failure/cache pattern.
- Feature routing tiers 1–3 remove code_paths; legacy tier 4 preserves them. The active feature specification starts at tier 1. Existing symbol records already include end_line; use those ranges rather than proposing another extraction field.
- Some completed consumer features remain excluded, and some reconciliation reports assert bindings that do not match files. File coverage is not proof of requirement correctness.
- Successful feature payloads have target, not scope; lookup telemetry's scope-null condition mislabels them empty. Implicit run IDs are process-local, while explicit correlated IDs already work. Usage capture records a run window but aggregates selected-session turns without filtering totals to that window.
- The framework's existing capability:compiled-kg-projection binding covers scripts/kg and its tests. capture-run-telemetry.py lacks a semantic binding in this snapshot; the new planning binding must cover that existing code.

## Economic observations

Brain F0010 delivery bb3cffb changed 79 authored graph lines and 56,320 generated changed lines. The latter is Git churn, not evidence of model token generation. Its recorded log has eight KG commands. CRM F0040's selected log has 30, including nine compiles, seven coverage writes and eight drift checks. These counts identify investigation targets rather than measured waste.

Whole-layer planning instructions potentially expose roughly 272k/540k characters in Brain/CRM, but the behavioral report found little actual full-layer loading. Small routes and concise diagnostics should be enforced without claiming those potential bytes were all consumed.

## Limits carried into acceptance

Net token savings, defect reduction and causality remain unproven. Session usage is not currently isolated to feature windows; generated-output bytes are not model output tokens; chars/4 is an estimate; maintenance/read/query calls have different costs. Independent relevance ground truth is necessary. For squash merges, the mainline parent may not be the graph the contributor used before coding. Unknown pre-build provenance produces unknown planning recall, not zero.

## Decisions for this feature

Keep the compiled source model, committed derived indexes, source precedence, CLI fallback, and explicit G7/G8/approval boundaries. Improve reliability and compact routes first. Evaluate accuracy before savings; record inconclusive economics honestly. Product-specific module and policy repairs remain consumer work.
