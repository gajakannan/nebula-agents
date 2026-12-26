<!-- GENERATED from agents/actions/spec/review.yaml + _contract.yaml — do not edit; run: python3 agents/scripts/render-prompts.py --action review -->
<!-- policy_version: 2026-12-05 | renderer_version: 1 -->


CONTRACT: Feature Evidence Contract | SCOPE: base-run-only | POLICY: 2026-12-05

NEBULA_PRODUCT_ROOT_BINDING: Before setup, discovery, or resume, bind the product root once. NEBULA_PRODUCT_ROOT is the canonical input in both a pasted prompt and the shell environment. An explicit operator value wins over the environment; stop for clarification if explicit selections disagree. Use only NEBULA_PRODUCT_ROOT for the input and all root placeholders. A value supplied in this prompt is valid even when the shell environment is empty; pass it explicitly to the resolver. Resolve relative paths (including ../) against the session's starting directory, normally nebula-agents, before changing directories: run `python3 agents/scripts/_product_root.py --product-root "<supplied path>"` from that directory, or omit the flag to read the environment. Replace the input value with the returned absolute NEBULA_PRODUCT_ROOT and echo it with its source. Pass that same absolute path as --product-root to every product-aware script, including init-run.py and resume-brief.py, and include it in every agent handoff. Do not rely on an export persisting between shell calls. On resume, reuse the recorded absolute root and reject a conflicting selection. If no value is supplied, ask for the product path; never infer it from a feature ID, scan siblings to choose a product, or default to a particular repository.

REQUIRED_INPUTS:
- MODE enum:[feature-scoped|standalone]
OPTIONAL_INPUTS:
- PR_URL
- SCOPE enum:[feature|path-set|codebase] required_when:[PR_URL unset]
- PATHS required_when:[SCOPE=path-set (auto from PR_URL)]
- FEATURE_ID required_when:[MODE=feature-scoped (from PR_URL when set)]
- RUN_ID required_when:[MODE=feature-scoped — the parent feature run ID]
- NEBULA_PRODUCT_ROOT =default:environment; required if unset
AUTO_RESOLVED:
- FEATURE_PATH = {NEBULA_PRODUCT_ROOT}/planning-mds/features/{FEATURE_ID}-{FEATURE_SLUG} (feature-scoped only)
- FEATURE_SLUG = kebab-case slug for {FEATURE_ID} from REGISTRY.md (feature-scoped only)
- OUTPUT_FOLDER = {NEBULA_PRODUCT_ROOT}/planning-mds/operations/evidence/runs/{RUN_ID} (feature-scoped only; MUST already exist, created by feature.md at G0)
- REVIEW_RUN_FOLDER = {NEBULA_PRODUCT_ROOT}/planning-mds/operations/evidence/runs/{REVIEW_RUN_ID} (standalone only)

RUN_ID: var=REVIEW_RUN_ID format=YYYY-MM-DD-[a-z0-9]{8} method=python3 -c import secrets; print(secrets.token_hex(4)) forbidden=uuid4
SESSION_SETUP: init-run.py --product-root {NEBULA_PRODUCT_ROOT} -> planning-mds/operations/evidence/... manifest=draft base_files=[README.md, action-context.md, artifact-trace.md, gate-decisions.md, commands.log, lifecycle-gates.log] artifacts=[coverage, diffs, test-results, security, screenshots]
CONTEXT: agents/ROUTER.md -> agents/agent-map.yaml -> agents/docs/AGENT-USE.md -> agents/docs/PROJECT-EXTENSIONS.md -> agents/actions/review.md -> feature-scoped only: {FEATURE_PATH}/feature-assembly-plan.md, {FEATURE_PATH}/STATUS.md, {OUTPUT_FOLDER}/evidence-manifest.json -> agents/code-reviewer/SKILL.md -> agents/security/SKILL.md (when SCOPE includes security review)
PRODUCT_CONTEXT: resolve NEBULA_PRODUCT_ROOT explicitly; run `python3 agents/scripts/project_context.py --product-root {NEBULA_PRODUCT_ROOT} --action review`; read returned instructions before work and after resume; context error blocks action; absent manifest preserves existing procedure.

GATES:
- R0 role=code-reviewer artifacts=[gate-decisions.md]
- R1 role=code-reviewer artifacts=[code-review-report.md, security-review-report.md]
- R2 role=code-reviewer artifacts=[]
    - MANUAL checkpoint `review-approval`: User reviews the findings; reviewers record verdicts. Compute the allowed outcome with gate_policy.py profile review-family. (requires: code-review-report.md; produces: review verdicts recorded (evidence-manifest.json role_results in feature-scoped mode))
- R3 role=code-reviewer artifacts=[]
    - run `python3 agents/product-manager/scripts/validate-feature-evidence.py --product-root {NEBULA_PRODUCT_ROOT} --feature {FEATURE_ID} --run-id {RUN_ID} --stage G3` (cwd: framework, timeout: 300s)

SEVERITY_GATE: profile=review-family tool=gate_policy.py coverage_min_pct=80
OWNERSHIP:
- code-reviewer: code-review-report.md
- security: security-review-report.md
FORBIDDEN:
- Generate run IDs with uuid4.
- Write role reports outside {OUTPUT_FOLDER} (feature-scoped) or {REVIEW_RUN_FOLDER} (standalone).
- Create a new run folder in feature-scoped mode — use the existing {OUTPUT_FOLDER} created by feature.md at G0.
- Mix feature-scoped and standalone outputs in one session.
- Skip security review when security_sensitive_scope=true in the feature manifest (security_required_missing_report_fails).
STOP_CONDITIONS:
- A critical code or security finding persists after one review cycle and the parent feature action expects this review to pass.
- Required security review is skipped when security_sensitive_scope=true (security_required_missing_report_fails).
- INSUFFICIENT_CONTEXT occurs — escalate, open raw artifacts, do not proceed on weak matches.
CONFLICT_RESOLUTION:
- code review APPROVED but security review FAIL -> blocking; resolve in the same change set or escalate.
- review reports disagree with manifest role_results -> fix the manifest at G5 signoff; the reports are authoritative.
- review attempted on a feature whose G2 has not yet passed -> halt; out of sequence.
NOTE[evidence_outputs]: code-review-report.md headings (§14): reviewed files, validation artifacts, severity-ranked findings,
recommendations with owner/follow-up, vertical-slice completeness, AC/test adequacy, architecture
compliance, coverage verification, Result. security-review-report.md headings (§14): reviewed surfaces,
threat boundary, auth/authz, validation, audit/logging, secrets/config, OWASP Top 10 coverage, findings,
recommendation disposition, Result. feature-scoped runs also append commands and validator results to the
parent feature run's commands.log and lifecycle-gates.log.
NOTE[kg_explore]: Optional, and only when `python3 {NEBULA_PRODUCT_ROOT}/scripts/kg/explore.py --status` reports enabled: prefer
`explore.py --scope <feature or story> [--symbol ID | --path FILE[:START-END]]` for governing decisions and exact
source. Reviewers choose their own scope and verify independently; the implementer's receipts are not review evidence.
Rules and limits: agents/docs/KNOWLEDGE-GRAPH.md, "Governed exploration (F0011)".
NOTE[modes]: feature-scoped: FEATURE_ID + RUN_ID (the parent feature run) are required; OUTPUT_FOLDER MUST already
exist (feature.md created it at G0) — do NOT create a new run folder; reports and manifest updates land
in the parent feature run. standalone: generate REVIEW_RUN_ID and create REVIEW_RUN_FOLDER; the run
produces NO feature evidence package and does NOT satisfy the per-feature review requirement — the
corresponding feature.md run must still produce its own G3 evidence.
NOTE[pr_target]: PR_URL is the usual target. `gh pr checkout <PR#>`, then
`gh pr view <PR_URL> --json title,headRefName,baseRefName,files` -> SCOPE=path-set, PATHS from
files[].path, DIFF_RANGE=origin/<baseRefName>..<headRefName>, and (feature-scoped) FEATURE_ID from the
F#### token in the title or headRefName. Explicit inputs always override values derived from PR_URL.
NOTE[session_setup]: Echo the resolved absolute {NEBULA_PRODUCT_ROOT} after root binding, before product discovery or writes. Generate any run ID in
contract format (an ISO YYYY-MM-DD date plus a secrets.token_hex(4) suffix); never uuid4, never
regenerate after start. feature-scoped: no run-folder creation. standalone: mkdir REVIEW_RUN_FOLDER and
initialize the six §8 base run files (README.md, action-context.md, artifact-trace.md, gate-decisions.md,
commands.log, lifecycle-gates.log).
NOTE[telemetry]: Append every shell command to the chosen output folder's commands.log per the §13 JSONL schema
(schema_version, timestamp with timezone, cwd, command, exit_code, artifacts[], redactions[]). Do not
leak secrets — secret-pattern checks fail the run.
