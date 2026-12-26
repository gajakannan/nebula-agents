<!-- GENERATED from agents/actions/spec/plan.yaml + _contract.yaml — do not edit; run: python3 agents/scripts/render-prompts.py --action plan -->
<!-- policy_version: 2026-12-05 | renderer_version: 1 -->


This prompt encodes the **Plan (Phase A + B)** (scope `base-run-only`, policy `2026-12-05`).

Before setup, discovery, or resume, bind the product root once. NEBULA_PRODUCT_ROOT is the canonical input in both a pasted prompt and the shell environment. An explicit operator value wins over the environment; stop for clarification if explicit selections disagree. Use only NEBULA_PRODUCT_ROOT for the input and all root placeholders. A value supplied in this prompt is valid even when the shell environment is empty; pass it explicitly to the resolver. Resolve relative paths (including ../) against the session's starting directory, normally nebula-agents, before changing directories: run `python3 agents/scripts/_product_root.py --product-root "<supplied path>"` from that directory, or omit the flag to read the environment. Replace the input value with the returned absolute NEBULA_PRODUCT_ROOT and echo it with its source. Pass that same absolute path as --product-root to every product-aware script, including init-run.py and resume-brief.py, and include it in every agent handoff. Do not rely on an export persisting between shell calls. On resume, reuse the recorded absolute root and reject a conflicting selection. If no value is supplied, ask for the product path; never infer it from a feature ID, scan siblings to choose a product, or default to a particular repository.

Required inputs:
- `FEATURE_ID` (format `F####`)
- `PHASE` — one of `A` | `B` | `A+B`
- `FEATURE_MODE` — one of `new` | `existing`

Optional inputs (defaults apply when omitted):
- `NEBULA_PRODUCT_ROOT` — default `environment; required if unset`

Auto-resolved (do not set; SESSION_SETUP / the orchestrator compute these):
- `FEATURE_INDEX_ROOT` — {NEBULA_PRODUCT_ROOT}/planning-mds/operations/evidence/features/{FEATURE_ID}-{FEATURE_SLUG}
- `FEATURE_PATH` — {NEBULA_PRODUCT_ROOT}/planning-mds/features/{FEATURE_ID}-{FEATURE_SLUG}
- `FEATURE_SLUG` — kebab-case slug for {FEATURE_ID} from REGISTRY.md
- `PLAN_RUN_FOLDER` — {NEBULA_PRODUCT_ROOT}/planning-mds/operations/evidence/runs/{PLAN_RUN_ID}

Generate `PLAN_RUN_ID` once per run — not per session — in the contract format `YYYY-MM-DD-[a-z0-9]{8}` using `python3 -c import secrets; print(secrets.token_hex(4))`. Do not use: uuid4.

Resuming an in-flight run in a new session: do NOT generate a new `PLAN_RUN_ID` and do NOT re-create the run. Run `python3 agents/scripts/resume-brief.py --product-root {NEBULA_PRODUCT_ROOT} --run-id <PLAN_RUN_ID>` first — it reports position, next gate, recorded decisions, current story, and scope in one read, so the session does not re-derive them. `init-run.py --resume` reuses the existing run folder.

Session setup (first session of the run only): create the run under `planning-mds/operations/evidence/`, initialize `evidence-manifest.json` (status `draft`) with the active contract version stamped, create the base run files (README.md, action-context.md, artifact-trace.md, gate-decisions.md, commands.log, lifecycle-gates.log) and artifact subdirs (coverage, diffs, test-results, security, screenshots). Run `agents/scripts/init-run.py --product-root {NEBULA_PRODUCT_ROOT} --action plan --feature {FEATURE_ID} --phase {PHASE}` to perform this.

Load context in this order, then navigate rather than eager-load:
First resolve NEBULA_PRODUCT_ROOT explicitly. Run `python3 agents/scripts/project_context.py --product-root {NEBULA_PRODUCT_ROOT} --action plan` and read the returned product instructions before action work, including after resume. A context error blocks the action; an absent project manifest preserves the existing context procedure.
1. `agents/ROUTER.md`
2. `agents/agent-map.yaml`
3. `agents/docs/AGENT-USE.md`
4. `agents/docs/PROJECT-EXTENSIONS.md`
5. `agents/actions/plan.md`
6. `{NEBULA_PRODUCT_ROOT}/planning-mds/features/REGISTRY.md`
7. `{NEBULA_PRODUCT_ROOT}/planning-mds/features/ROADMAP.md`
8. `{NEBULA_PRODUCT_ROOT}/planning-mds/BLUEPRINT.md`
9. `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/lookup.py {FEATURE_ID} --view routing --run-id {PLAN_RUN_ID}`

Gates (run each stage through `agents/scripts/run-gate.py`, in order):
- **G1 — Clarification** (role: product-manager; artifacts: none)
    - judgment: Step 1.5 Requirements Clarification: the PM resolves open requirement questions before approval.
- **G2 — Tracker sync (Phase A)** (role: product-manager; artifacts: none)
    - judgment: Step 1.75 mandatory tracker synchronization (REGISTRY.md / ROADMAP.md / BLUEPRINT.md /
STORY-INDEX.md) before Phase A approval.
- **G3 — Phase A approval** (role: product-manager; artifacts: gate-decisions.md)
    - MANUAL checkpoint `approve-phase-a`: User reviews requirements; PM records the explicit approval token in gate-decisions.md. (requires: gate-decisions.md; produces: phase-a-approved)
    - run `python3 agents/scripts/approve-plan.py --product-root {NEBULA_PRODUCT_ROOT} --feature {FEATURE_ID} --run-id {PLAN_RUN_ID} --stage G3` (cwd: framework, timeout: 120s)
    - judgment: Step 2 Phase A review. No gate may be passed without an explicit approval token recorded in
gate-decisions.md. approve-plan.py publishes a PHASE=A planning approval after the attestation,
superseding earlier planning approvals only. PHASE=A+B remains pending until G5; never manually
set the manifest approved at the Phase A checkpoint.
- **G4 — Ontology sync (Phase B)** (role: architect; artifacts: none)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/compile.py` (cwd: product, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py --check-drift` (cwd: product, timeout: 300s)
    - judgment: Step 3.5: align the ontology with the assembly plan by editing the kg-source shards — the feature
shard (planning-mds/kg-source/features/{FEATURE_ID}.yaml: status/name/rationale + affects/depends_on/
governed_by/uses_* + story_mappings) and the node shards (kg-source/nodes/**: capabilities one-file-per-node,
adrs/endpoints/schemas aggregate files). Then compile.py regenerates the projection trio + REGISTRY/ROADMAP
regions — NEVER hand-edit canonical-nodes.yaml / feature-mappings.yaml / solution-ontology.yaml or the
tracker regions (the product CI's kg-reproducibility gate rejects hand-edits). kg validate --check-drift
must exit 0. Only the Architect edits the kg-source shards feeding canonical-nodes/solution-ontology.
- **G5 — Phase B approval and exit validation** (role: architect; artifacts: gate-decisions.md)
    - run `python3 agents/product-manager/scripts/validate-stories.py {FEATURE_PATH}` (cwd: framework, timeout: 300s)
    - run `python3 agents/product-manager/scripts/generate-story-index.py {NEBULA_PRODUCT_ROOT}/planning-mds/features/` (cwd: framework, timeout: 120s)
    - run `python3 agents/product-manager/scripts/validate-trackers.py --product-root {NEBULA_PRODUCT_ROOT} --skip-feature-evidence` (cwd: framework, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py --write-coverage-report` (cwd: product, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py --check-drift` (cwd: product, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py --check-reproducible` (cwd: product, timeout: 300s)
    - run `python3 agents/scripts/validate_templates.py` (cwd: framework, timeout: 300s)
    - MANUAL checkpoint `approve-phase-b`: User reviews architecture; the Architect records the explicit approval token in gate-decisions.md after exit validation is green. Make any approval-status edits to planning artifacts (STATUS/README/PRD/assembly plan/ADR/kg-source shard), attest, then re-run G5 so the post-approval operations refresh the KG. (requires: gate-decisions.md; produces: phase-b-approved)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/compile.py` (cwd: product, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py --write-coverage-report` (cwd: product, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py --check-reproducible` (cwd: product, timeout: 300s)
    - run `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/validate.py` (cwd: product, timeout: 300s)
    - run `python3 agents/product-manager/scripts/validate-trackers.py --product-root {NEBULA_PRODUCT_ROOT} --skip-feature-evidence` (cwd: framework, timeout: 300s)
    - run `python3 agents/scripts/approve-plan.py --product-root {NEBULA_PRODUCT_ROOT} --feature {FEATURE_ID} --run-id {PLAN_RUN_ID} --stage G5` (cwd: framework, timeout: 120s)
    - judgment: Step 4 Phase B review. Exit-validation commands run in order and all exit 0 before approval.
After the operator's approval token: record it in gate-decisions.md, make every approval-status
edit to planning artifacts, attest the checkpoint, then re-run G5. The post-approval operations
recompile, rewrite coverage-report.yaml and finish KG checks with the plain validate.py (the product CI's
knowledge_graph_sync gate; --check-drift and --check-reproducible do not check coverage
freshness). Make no planning edit after that re-run. If one is unavoidable, run compile.py,
validate.py --write-coverage-report and the plain validate.py again before committing (the
product pre-commit hook enforces the same check).
kg validate --check-reproducible must pass: every committed compiled projection + REGISTRY/ROADMAP/
STORY-INDEX region must equal compile(source), so a hand-edited or un-recompiled generated file fails
here (mirrors the product's kg-reproducibility CI gate) — fix by editing kg-source shards and rerunning
compile.py, never by editing the generated file.
Do NOT call validate-feature-evidence.py at plan — there is no feature evidence package yet.
Do NOT run validate-trackers.py --all-feature-evidence as plan closeout; repo-wide feature-evidence validation is an explicit health/audit action.
The final approve-plan.py operation verifies the attested approval and completed exit operations,
records supersedes/superseded_by links, supersedes prior base-run-only planning approvals, and
publishes this manifest approved last. It is idempotent and never changes feature-completion
approvals or creates latest-run.json. If interrupted, resume this run; do not manually approve it.

Severity gate profile: `none` (compute allowed outcomes with `agents/scripts/gate_policy.py`; coverage floor is 80%).

Ownership (strict):
- **architect** owns: feature-assembly-plan.md, ADRs, API contract updates, schema updates, kg-source/** shards (nodes/** + the feature shard) — compiled by compile.py into canonical-nodes.yaml/feature-mappings.yaml/solution-ontology.yaml + REGISTRY/ROADMAP regions; never hand-edit the generated files
- **product-manager** owns: PRD.md, persona files, acceptance-criteria-checklist.md, story breakdown, STATUS.md skeleton

Forbidden:
- Generate PLAN_RUN_ID with uuid4 or any non-contract format.
- Write or consume current-run.json for any reason.
- Produce role reports (g0-*, test-*, code-review-*, etc.) — those belong to the feature action.
- Create a feature evidence package at FEATURE_INDEX_ROOT during plan.
- Skip the APPROVAL or ONTOLOGY SYNC gates.
- Author canonical or ontology shards outside the Architect phase.
- Hand-edit the compiled KG projections (canonical-nodes/feature-mappings/code-index/solution-ontology.yaml) or the REGISTRY/ROADMAP/STORY-INDEX generated regions — edit kg-source/** shards and run compile.py (the kg-reproducibility CI gate rejects hand-edited generated files).
- Treat lookup/KG mappings as authoritative over raw artifacts.
- Climb past max_auto_tier without recording a workstate.py escalate event.
- Mark a plan manifest approved manually or supersede feature-completion approvals during plan closeout.

Stop conditions:
- PRD approval refused by user.
- Architecture approval refused by user.
- Ontology sync gate fails and cannot be reconciled.
- kg validate.py --check-drift fails after one repair cycle.
- A canonical node edit is attempted outside the Architect role.

Conflict resolution:
- PRD vs architecture conflict -> resolve in Phase B before architecture approval; do not silently change the PRD.
- existing assembly plan vs new architecture -> log reconciliation in gate-decisions.md; never silently overwrite.
- ontology binding conflict -> halt; resolve in kg-source/nodes/** and compile.py first.

Note (dependency_audit): Identify direct/impacted feature dependencies from the PRD, architecture notes, feature-mappings.yaml,
and KG lookup output; record approved dependency evidence references or "audit pending" notes in
artifact-trace.md or gate-decisions.md. Do not substitute repo-wide feature-evidence validation.

Note (feature_path_outputs): In {FEATURE_PATH}: PRD.md, persona files, acceptance-criteria-checklist.md, story files, STATUS.md
skeleton (Phase A); feature-assembly-plan.md, ADRs, README.md, GETTING-STARTED.md (Phase B).
feature-assembly-plan.md is NOT a plan deliverable in the run folder — it is authored here but
belongs to the feature action's G0 for the same FEATURE_ID.

Note (kg_explore): Optional, and only when `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/explore.py --status` reports enabled: prefer
`explore.py --scope <feature or story> [--symbol ID | --path FILE[:START-END]]` for governing decisions and exact
source. A partial or blocked verdict never shows that no decision applies; read the governing documents it names.
Rules and limits: agents/docs/KNOWLEDGE-GRAPH.md, "Governed exploration (F0011)".

Note (kg_generated_files): The KG projections (knowledge-graph/{canonical-nodes,feature-mappings,code-index,solution-ontology}.yaml)
and the REGISTRY/ROADMAP/STORY-INDEX generated regions are COMPILED from planning-mds/kg-source/** by
scripts/kg/compile.py — never hand-edit them (the product's kg-reproducibility CI gate, validate.py
--check-reproducible, fails a PR when a committed generated file != compile(source)). To map the feature
at Phase B: (1) edit the feature shard kg-source/features/{FEATURE_ID}.yaml — set status (e.g. planned),
name, rationale; remove any coverage_excluded; add affects/depends_on/governed_by/uses_api_contract/
uses_schema and inline story_mappings (story path = full path); (2) add node shards under kg-source/nodes/
(capabilities = one file per node; adrs/endpoints/schemas = aggregate files); node source_docs use logical
F####/file.md refs resolved via the feature shard path. Then run compile.py (G4 kg-compile), then
validate.py --check-drift (G4) and --check-reproducible (G5). A pre-commit hook mirroring the CI gate is
recommended in the product repo so drift is caught before push.

Note (phase_mode_matrix): PHASE=A,new -> create {FEATURE_PATH} and scaffold PRD/personas/stories/STATUS skeleton.
PHASE=A,existing -> update existing planning artifacts; STATUS.md story provenance rows are
append-only. PHASE=B,new -> REJECT (run architecture only after requirements exist).
PHASE=B,existing -> update feature-assembly-plan.md + ontology bindings.
PHASE=A+B -> Phase A then Phase B.

Note (session_setup): Resolve {NEBULA_PRODUCT_ROOT} and echo the absolute path on the first turn, THEN run
`python3 agents/scripts/init-run.py --action plan --feature {FEATURE_ID} --phase {PHASE} --product-root {NEBULA_PRODUCT_ROOT}`.
It mints {PLAN_RUN_ID}, resolves {FEATURE_SLUG}/{FEATURE_PATH}/{PLAN_RUN_FOLDER} from REGISTRY.md, and
creates the base-run skeleton (base run files under runs/{PLAN_RUN_ID}/). Use its JSON output for every
variable below — resolve {FEATURE_SLUG} now, at session setup, not on demand at a later gate. init-run
is base-run-only for plan: it does NOT create a feature evidence package (the feature index root is
created later by the feature action for the same FEATURE_ID).
