# Security assessment — API PenTest Suite

**Assessment type:** source-code review of the repository's default branch  
**Baseline reviewed:** `main` at commit `e2e820326f55e09b2c49ff336c82d4c536d338b4`  
**Scope:** repository source, packaging, tests, documentation, and CI configuration  
**Limitations:** no live target was scanned; no authenticated penetration test, runtime deployment test, or third-party audit was performed.

## Executive summary

The project is a Python command-line HTTP scanner. It is not itself an API server and does not expose an API surface to deploy. The current implementation is a useful prototype, but its findings are heuristic and must not be represented as proof of exploitability or as a complete OWASP API Security Top 10 assessment.

## Findings observed in source

| Priority | Area | Observation | Risk / impact |
|---|---|---|---|
| Critical | TLS validation | The HTTP client disabled hostname and certificate validation and lowered OpenSSL security level. | Scanner traffic and credentials could be intercepted; HTTPS target identity was not verified. |
| High | Authentication test | JWT `alg:none` branch referenced undefined variable `status2` rather than the returned `status`. | Runtime NameError when a bearer JWT is supplied; auth module can abort. |
| High | BOLA test | Query-parameter guard used a negated digit check before converting the value to int. | Non-numeric values could cause ValueError; empty values were mishandled. |
| High | OWASP mapping | SQL injection is labelled API8 and SSRF/CORS are both labelled API7. | Mapping is inconsistent with OWASP API Security Top 10 2023; CORS is not a standalone API Top 10 category. |
| High | Detection quality | HTTP 200 alone is treated as evidence of BOLA, authentication bypass, SSRF, mass assignment, or missing rate limiting. | False positives; status codes do not establish access to another user's data or server-side fetch behavior. |
| High | Coverage | No meaningful checks for API6 Sensitive Business Flows, API9 Improper Inventory Management, or API10 Unsafe Consumption of APIs. API8 Security Misconfiguration is not assessed comprehensively. | The tool does not cover the full 2023 Top 10 despite broad product wording. |
| Medium | Test quality | Smoke suite contains a test against public httpbin.org. | CI depends on external network availability and third-party service behaviour. |
| Medium | CI quality | Existing flake8 workflow marks broad lint findings as non-fatal and tests only Python 3.9–3.11. | Weak quality gate and incomplete supported-version coverage. |
| Medium | Packaging | `pyproject.toml` points the console entry point at `api_pentest`, while source is under `src/` without a package-dir mapping. | Installed console script may fail to import the module. |
| Medium | Security policy | SECURITY.md still contains template version numbers and generic reporting instructions. | Vulnerability disclosure process is unclear. |
| Low | Repository hygiene | Compiled `src/__pycache__/*.pyc` is committed. | Unnecessary generated binary and noisy diffs. |

## OWASP API Security Top 10 (2023) coverage

| Category | Assessment |
|---|---|
| API1 Broken Object Level Authorization | Numeric ID mutation only; meaningful verification needs two identities and response-content comparison. |
| API2 Broken Authentication | Limited unauthenticated and JWT probes; not a full token/session assessment. |
| API3 Broken Object Property Level Authorization | Sensitive-field keyword scan is not sufficient to assess property-level authorization or excessive data exposure. |
| API4 Unrestricted Resource Consumption | Fixed 20-request burst; no configurable safe budget or resource-consumption model. |
| API5 Broken Function Level Authorization | HTTP verb probing does not establish role-based function authorization. |
| API6 Unrestricted Access to Sensitive Business Flows | Not implemented. |
| API7 Server Side Request Forgery | Parameter-name heuristics; HTTP 200 does not prove server-side fetch behaviour. |
| API8 Security Misconfiguration | Limited response-header check only. |
| API9 Improper Inventory Management | Not implemented; no API specification/asset inventory comparison. |
| API10 Unsafe Consumption of APIs | Not implemented; no third-party API trust or response-validation analysis. |

## Changes prepared on the review branch

- Re-enabled normal TLS certificate and hostname verification.
- Fixed the undefined JWT status variable.
- Corrected BOLA query-parameter numeric handling.
- Added early validation for absolute target URLs and positive timeout/retry values; disallowed credentials embedded in URLs.
- Replaced the external httpbin smoke test with a local HTTP fixture.
- Added regression tests for TLS verification, empty BOLA query values, and JWT probe execution.
- Corrected the setuptools src-layout configuration and repository URLs.
- Replaced the permissive legacy CI workflow with a Python 3.9–3.13 test/build matrix, Ruff lint, Bandit, and pip-audit.

## CI validation status

The GitHub Actions run on the pre-follow-up PR head (`4e9e4cdf97bfee4fd8e681f2a11f6009bf0975e9`) recorded:
- Ruff lint and pytest passed on Python 3.9, 3.10, 3.12, and 3.13.
- Python 3.11 lint and pytest passed.
- Bandit and pip-audit passed.
- The Python 3.11 distribution build failed because the setuptools package-data table used an invalid empty package key.

The follow-up changes the package-data key to the supported wildcard (`*`). A fresh build result for that correction is still pending; therefore package build readiness is not yet verified.

## Follow-up hardening prepared in PR #3

- Enforced an exact target origin (scheme, hostname, and port) for scanner HTTP requests.
- Blocked redirects that leave the authorized target origin.
- Added a total request budget (default 100; maximum 500), counting retries, and a default retry delay.
- Removed direct cloud-metadata, loopback, and private-network SSRF parameter payloads; active SSRF probing now requires an explicit HTTPS callback controlled by the operator.
- Added a `confidence` field; heuristic findings default to `suspected`. HTTP status alone is not a confirmed finding.
- Added a partial API9 OpenAPI JSON route comparison.
- Corrected category mapping for mass assignment (API3), CORS (API8), and SQL injection (supplementary).
- Added loopback integration tests for a controlled API and cross-origin redirect blocking.

API6 and API10 remain explicitly unimplemented because meaningful testing requires application-specific business-flow definitions and source/integration visibility into upstream API consumption. API1, API2, API3, API4, API5, API7, API8, and API9 are partial/heuristic. See `OWASP_COVERAGE.md`.

## Production-readiness gates still required

1. Run the new CI workflow and resolve all findings; this review environment cannot execute the GitHub Actions runner.
2. Add explicit safe-scan scope controls, request budgets, and a documented authorization process.
3. Rework results to distinguish `confirmed`, `suspected`, and `not tested`; a generic HTTP 200 must not confirm a vulnerability.
4. Implement missing API6/API9/API10 coverage and correct API3/API7/API8 taxonomy.
5. Replace URL/parameter heuristics with OpenAPI-aware test cases and paired low-privilege/high-privilege identities.
6. Add integration fixtures for redirects, TLS errors, timeouts, non-JSON responses, rate limiting, and report escaping.
7. Configure branch protection and required CI checks.
8. Treat distribution as a CLI package (PyPI or signed release artifacts), not web hosting. Do not publish scan reports containing tokens, personal data, or sensitive response evidence.

## Safe-use requirements

Only test systems for which written authorization and a defined scope exist. Start with non-destructive checks. Destructive SQL payloads, mutation requests, metadata-service probes, and high-volume rate tests should be opt-in, bounded, and run only in controlled environments.
