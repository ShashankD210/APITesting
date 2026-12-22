# Architecture and implementation roadmap

## Current design

The current application is a single-file Python CLI. It includes HTTP request handling, a set of heuristic test functions, shared global scan state, and JSON/HTML/PDF report generation. Origin checks and redirect restrictions exist, and requests are bounded by a configurable budget. This is suitable for a small CLI prototype but makes independent module testing and policy enforcement harder.

## Target modular design

- **CLI and configuration:** parse arguments, validate the authorization manifest, load OpenAPI inventory, and construct an immutable scan configuration.
- **Scope/policy engine:** deny by default; enforce exact approved origins, path allowlists/denylists, method allowlists, request/time budgets, redirect policy, and explicit active-probe permissions.
- **Orchestrator:** schedule modules, enforce shared rate/request budgets, apply cancellation and record module outcomes.
- **Modules:** isolated API1–API10 and supplementary checks with declared methods, side effects, prerequisites, and evidence requirements.
- **Evidence engine:** retain sanitized request/response metadata, baseline comparisons, confidence rationale, timestamps, and reproducible references.
- **Report and audit layer:** JSON as canonical output, with HTML/PDF renderers; hash reports and emit assessment metadata.

## OWASP API Security Top 10 (2023) coverage plan

| Category | Required validation |
|---|---|
| API1 BOLA | Two authorized test identities, owner/tenant-separated objects, baseline and cross-identity response comparison |
| API2 Broken Authentication | Anonymous, invalid, expired, revoked, malformed tokens; OAuth/OIDC/session lifecycle and token validation |
| API3 BOPLA | Paired roles, writable-property allowlists, response-property authorization, persistence verification |
| API4 Unrestricted Resource Consumption | Controlled low-rate ramp, response headers, latency and resource budgets; no uncontrolled load |
| API5 BFLA | Role/function matrix and expected authorization outcomes; avoid mutating methods unless explicitly approved |
| API6 Sensitive Business Flows | Application-specific abuse cases, business invariants, quotas and replay/idempotency controls |
| API7 SSRF | Owner-controlled callback correlation; no metadata or private-network probing |
| API8 Security Misconfiguration | TLS, CORS, headers, error handling, deployment and cloud configuration baselines |
| API9 Improper Inventory Management | OpenAPI diff plus approved asset inventory, version lifecycle, shadow/legacy API review |
| API10 Unsafe Consumption of APIs | Source/integration review of upstream trust, schema validation, redirects, timeouts and response parsing |

A category is not fully covered merely because a heuristic request is sent. Report each check as automated, partial, manual, or not assessed.

## Integration test environment

Use a disposable local/containerized API fixture with separate user and administrator identities, tenant-owned objects, deterministic auth tokens, seeded records, request counters, and reset/rollback support. Include explicit expected outcomes and verify that tests cannot reach external networks. Run write probes only against this fixture after explicit opt-in. Never use production customer data.

## Reporting requirements

Each finding should include category, severity, confidence, affected route, test identity/context, sanitized evidence, baseline/comparison, timestamp, tool version, remediation guidance, and limitations. HTTP status alone is never confirmation. A confirmed result requires an explicit evidence predicate for that vulnerability class and reproducible verification.

## Deployment and operations

- Install from a verified wheel in a clean virtual environment.
- Keep runtime permissions minimal; do not run as root.
- Store credentials in a secret manager/environment injection, never command history or reports.
- Set explicit request budgets and nonzero delays; use a test target and written authorization.
- Retain signed release artifacts, SBOM, CI provenance, scan reports and audit metadata according to policy.
- Document incident escalation, false-positive triage, retest and evidence deletion.
