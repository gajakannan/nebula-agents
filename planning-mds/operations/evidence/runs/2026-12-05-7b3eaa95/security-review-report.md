# F0010 Security Review

Date: 2026-12-06
Feature: F0010 — Knowledge Graph Reliability and Efficient Retrieval
Run: 2026-12-05-7b3eaa95
Reviewer role: Security, independent of implementation and parallel Code Review
Assessment status: PASS

## Reviewed surfaces

Reviewed extraction and publication, source/compilation containment, bounded CLI/MCP routing and explicit exports, planning/reconciliation validation, telemetry attribution and privacy, deterministic generation reuse, portable diagnostics, dependency changes and validation container. The review used the approved F0010 stories/assembly plan, ADR-010, Security role and security reference checklists. Implementation was read-only during review; attack probes mutated temporary fixtures only. The final reviewed implementation hashes and scan triage are recorded in [triage.json](artifacts/security/triage.json).

No open Critical, High, Medium or Low vulnerability was identified in the reviewed F0010 changes. This verdict permits progression to the implementation approval checkpoint; it does not approve that checkpoint, promote compact defaults, deploy, or authorize consumer rollout.

## Threat boundary

This is local framework CLI/MCP tooling under the operator's OS account. There is no new HTTP application, database, tenant boundary, identity provider, secret store or network listener. Assets are authored graph/source integrity, generated indexes and manifests, approval/gate integrity, run evidence and transcript confidentiality. Entry points include CLI/MCP arguments, authored bindings, local indexes/cache/recovery metadata, filesystem links, Git revisions and supplied/discovered transcript records. Graph/index content is data and routing evidence, not executable authority or proof of source correctness.

| STRIDE threat | Verified control |
| --- | --- |
| Spoofing: caller-written success metadata impersonates a successful generation | Disk JSONL is audit-only; only a successful execution observed in the current runner process authorizes reuse. Run/stage/operation and current fingerprints must match. |
| Tampering: recovery/export metadata overwrites source or escapes the product | Publication/recovery use exact output allowlists and validate all records before writes. Export/state/source paths reject relevant symlinks or resolved escapes. Command-log and default telemetry redirection attacks are rejected. |
| Repudiation: usage or reuse is attributed to the wrong run | Explicit identity takes precedence; identified turns require the closed UTC window and session/message deduplication. Reuse records an audit event. Local files remain mutable by their owning OS user. |
| Information disclosure: tool errors or diagnostics persist source/transcript bodies | Extractor stderr becomes a bounded byte-count diagnostic. Portable YAML errors emit a constant message. Routing emits paths/ranges, not source bodies; telemetry emits metadata/numeric summaries. |
| Denial of service: oversized retrieval or missing extractors becomes apparent success | UTF-8 byte/item budgets enforce partial/omission envelopes. Required extractor failure rejects publication; completion/freshness validation rejects malformed, incomplete and stale receipts. |
| Elevation of privilege: routing, cached PASS data or reconciliation bypasses lifecycle approval | Retrieval cannot grant approval. Reuse excludes validation/judgment/checkpoints. New dated reconciliation verifies actual changed paths and the run's SCM baseline; older frozen policy retains its original contract. |

## Authentication and authorization

The OS account remains the authentication boundary. No application authentication/session behavior changed. Read-only retrieval has no approval authority. Lifecycle checkpoints remain explicit, including G4. Consumer pins and global MCP configuration were not changed by this implementation. Same-account arbitrary code execution or deliberate modification of the framework itself is outside this local tool's isolation guarantee.

## Validation and failure safety

Final independent dynamic probes passed **16/16**: lock directory/leaf symlinks; all-record recovery validation; publication-output escape; expected artifact-set and malformed manifest validation; inside/outside export aliases; bound-source escape; stderr privacy; UTF-8/invalid budgets; malformed portable YAML; forged disk receipts; command-log escape; default telemetry escape; and invalid MCP routing options. See [probe source](artifacts/security/dast-probes.py), [raw results](artifacts/security/dast.stdout) and [stderr](artifacts/security/dast.stderr).

Independent targeted extraction/routing/reuse/attribution regressions passed **30 tests** on the final implementation: [stdout](artifacts/security/security-regressions.stdout), [JUnit](artifacts/security/security-regressions.xml). The existing security planning artifact audit also passed: [raw result](artifacts/security/planning-audit.stdout).

## Audit and logging

Generation receipts, fingerprints and explicit partial/stale outcomes provide traceability without treating mutable evidence as approval authority. Usage selection requires matching run identity and timestamps and distinguishes excluded/ambiguous records. Unknown usage remains null/inconclusive; source-size estimates are not billed tokens or dollar costs. Whole-session totals are separately labeled. The default telemetry path rejects symlink/containment escapes and drops unavailable telemetry without changing query correctness. Explicit telemetry destinations retain their explicit caller-selected semantics.

## Secrets and configuration

The refreshed secret scan covered **164 changed files**, including untracked implementation, authored artifacts and generated indexes; historical/run evidence directories were excluded. It used offline detection (`--no-verify`), so candidate values were not submitted for credential verification. All **491** reports were reviewed: 478 deterministic digests, 11 public package-integrity hashes, one `SecretScanner` type annotation, and one synthetic containment-test literal. No usable credential was found. [Raw detector output](artifacts/security/secrets.stdout) and [triage](artifacts/security/triage.json) preserve the evidence.

The validation image now runs as UID/GID 1000 rather than root. No new credential, remote provider call or global configuration is required for the feature. Transcript bodies are not exported by the usage summary.

## Security scans and findings

All four manifest scan classes have actual, resolvable raw evidence; no blanket waiver is used.

| Class | Actual scope and result | Evidence |
| --- | --- | --- |
| Dependency | Python requirements plus resolved transitive dependencies: 10 packages, no known advisories. | [Python audit](artifacts/security/dependency-python-complete.stdout) |
| Dependency | TS package, pnpm lock and workspace overrides: 11 dependencies, no advisories after remediation. | [pnpm audit](artifacts/security/dependency-pnpm.stdout) |
| Dependency | Isolated C# restore and inventory: 3 packages; vulnerability query reported no affected packages. | [Restore](artifacts/security/dependency-dotnet-restore.stdout), [inventory](artifacts/security/dependency-dotnet-inventory.stdout), [audit](artifacts/security/dependency-dotnet-complete.stdout) |
| Secrets | detect-secrets 1.5.0: 491 reviewed false positives; no credential finding. | [Raw output](artifacts/security/secrets.stdout) |
| SAST | Bandit 1.9.4 on 21 changed production Python files: 29 reports, all triaged below. | [Raw output](artifacts/security/sast.stdout) |
| DAST | Local dynamic attack harness: 16 passed, 0 failed. This is local CLI/helper/MCP testing, not an HTTP/ZAP scan. | [Raw output](artifacts/security/dast.stdout) |

The initial TS audit found seven transitive advisories in `brace-expansion` 5.0.7 and `minimatch` 10.2.5. Updated workspace overrides/lockfile remediate them; the initial result remains in [the initial audit](artifacts/security/dependency-pnpm.stdout.initial). Actual `minimatch` 11.0.8 engine metadata is `20 || >=22`, compatible with the newly declared extractor Node >=22 requirement: [metadata](artifacts/security/dependency-node-engines.stdout). Mixed-language regression execution belongs to the implementation/QE evidence; this review does not infer parser correctness from an audit result.

Bandit returned four Medium B108 reports for the validator's literal `/tmp` and `/var/tmp` rejection strings; these do not create temporary files. Its 25 Low reports cover intentional direct-argv subprocess use/imports and trusted local PATH lookup, a report type assertion, telemetry/invalid-row aggregation exception handling, a regex character class and the `test` bucket constant. Reviewed calls do not introduce shell interpolation or grant approval on swallowed errors. These are scanner observations, not unresolved vulnerabilities requiring a risk waiver. Bandit used `--exit-zero` to retain findings for review; exit zero alone was not treated as a clean security verdict. Bandit does not scan C#/JavaScript; their relevant extractor changes received manual review and dynamic boundary checks.

Reproducible commands, source scope and exact hashes are in [scan commands](artifacts/security/scan-commands.json), [dependency commands](artifacts/security/dependency-extra-commands.json), [scope](artifacts/security/scope.json), [scan driver](artifacts/security/scan-driver.py) and [dependency driver](artifacts/security/dependency-driver.py). A subsequent lifecycle-only `STATUS.md` edit does not change the recorded reviewed implementation hashes.

## OWASP Top 10 and review dimension coverage

| Category / dimensions | Assessment |
| --- | --- |
| A01 Access control; authentication/access control dimensions | Local OS boundary and lifecycle authority preserved; containment and replay/provenance attacks above passed. No tenant/authentication surface added. |
| A02 Cryptography; sensitive data exposure / secrets management | No new encryption/key protocol. Routing/telemetry minimize content; credential scan and diagnostic privacy probes passed. |
| A03 Injection; injection resistance | Direct argv execution, revision option guards and shell-quoted displayed continuation commands reviewed. No new SQL/shell interpolation surface. |
| A04 Insecure design; failure safety | Raw source remains authoritative; explicit unknown/partial/stale states and recovery/reuse restrictions avoid trusting generated assertions. |
| A05 Configuration; security configuration | Explicit product-root selection and portable CLI fallback preserved; non-root validation image; no automatic global MCP configuration. |
| A06 Components; component risk | All three dependency ecosystems audited; detected TS advisories remediated and rescanned. Base-image/OS-package vulnerability scanning is outside these package audits. |
| A07 Authentication failures; authentication robustness | No changed password, token, MFA, cookie or session lifetime surface. Explicit run identifiers are correlation metadata, not authenticated identities. |
| A08 Integrity; auditability | Allowlisted recovery/output paths, complete-generation verification, source fingerprints and trusted in-memory reuse verified. Local evidence is not cryptographically tamper-proof against the owning user. |
| A09 Logging; observability and auditability | Sanitized metadata, attributable usage, separate estimates and null unknown economics reviewed. Logs do not substitute for approvals or verified task completion. |
| A10 SSRF; API abuse and resilience | No new network fetch endpoint. Bounded routing and malformed-input/escape probes apply to the local interface; HTTP rate limiting/CORS/cookie controls are inapplicable. |

## Residual risk and result

The accepted operating model remains a trusted local OS account running repository tooling. SHA digests establish freshness/integrity comparison, not cryptographic provenance against that account. Dependency results are a dated advisory snapshot; finite scanner rules cannot prove absence of every secret or vulnerability. No remote application penetration test, image-CVE scan, billed-token savings or consumer rollout is claimed by this review.

Result: PASS. No unresolved security finding blocks F0010 from proceeding to G4 user approval.
