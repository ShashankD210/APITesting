# OWASP API Security Top 10 (2023) coverage

This is an honest capability matrix for the current CLI. A module name or heuristic probe is not evidence that a category is fully tested.

| OWASP 2023 | Current support | Important limitation |
|---|---|---|
| API1 Broken Object Level Authorization | Partial heuristic | Numeric path/query mutation only. Requires two authorized identities and object-level response comparison for a defensible result. |
| API2 Broken Authentication | Partial heuristic | Anonymous and JWT `alg:none` probes only; no complete OAuth/OIDC/session lifecycle test. |
| API3 Broken Object Property Level Authorization | Partial heuristic | Sensitive response-key scan and mass-assignment probe. Does not verify role/property authorization with paired identities. |
| API4 Unrestricted Resource Consumption | Partial, bounded heuristic | Request budget is now configurable and capped. A short sample cannot prove resource exhaustion or robust rate-limit design. |
| API5 Broken Function Level Authorization | Partial heuristic | HTTP method probes do not verify role-based function access. |
| API6 Unrestricted Access to Sensitive Business Flows | Not yet automated | Requires business-specific flow definitions, abuse cases, user/account context, and expected business invariants. Generic repeated GETs would be misleading. |
| API7 Server Side Request Forgery | Opt-in, suspected only | Uses an owner-controlled HTTPS canary URL. Confirm using callback logs; no metadata/private-network probes are sent. |
| API8 Security Misconfiguration | Partial | CORS and security response-header checks; no complete TLS, cloud, deployment, or configuration baseline. |
| API9 Improper Inventory Management | Partial OpenAPI comparison | Compares the target route with a supplied local OpenAPI JSON document and flags unmatched/deprecated routes. It cannot discover all shadow, legacy, or undocumented deployments. |
| API10 Unsafe Consumption of APIs | Not yet automated | Requires source-code or integration visibility into upstream API trust boundaries, schema validation, redirects, timeouts, and untrusted response handling. A black-box scan of the exposed endpoint cannot establish this. |

## Taxonomy corrections

- Mass assignment belongs under API3 (Broken Object Property Level Authorization), not API6.
- CORS and security headers are configuration concerns under API8.
- SQL injection is a useful supplementary test, but it is not a standalone category in the OWASP API Security Top 10 (2023).
- SSRF is API7.

## Evidence and result handling

- Heuristic findings are recorded as `suspected`.
- A status code alone never sets a finding to `confirmed`.
- API9 route mismatch is a review lead, not proof of a shadow API.
- API6 and API10 require application-specific threat models and integration/source review before claiming coverage.

Do not advertise the tool as providing complete OWASP API Top 10 coverage until the missing categories and identity-aware test requirements are implemented and independently validated.
