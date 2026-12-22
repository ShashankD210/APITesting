# Safe scanning and scope controls

## Authorization and scope

Only scan assets for which you have written authorization. The CLI accepts one target origin at a time. Requests to another scheme/host/port are rejected, and redirects are followed only when they remain on that exact origin. DNS aliases and alternate ports are treated as different origins; use the canonical authorized origin.

The scanner does not currently resolve a formal multi-host scope file. By default, active write-oriented probes (PUT/DELETE/PATCH method tests, mass assignment, and SQL injection) are skipped. Use `--enable-active-probes` only in a disposable, authorized test environment. The default scan method must be GET or HEAD. Do not work around origin enforcement by passing untrusted redirectors or proxy URLs.

## Request budget

- `--max-requests` limits total HTTP attempts, including retries.
- Default: 100 requests; permitted range: 1–500.
- Default inter-retry delay: 0.2 seconds; set `--delay` higher to reduce request rate.
- `--timeout` applies to each request.
- The budget is a hard cap for a single CLI run. A retry consumes budget.

Example:

```bash
api-pentest -u https://api.example.test/v1/health \
  --modules headers inventory --openapi ./openapi.json \
  --max-requests 30 --timeout 5 --delay 0.5 --yes
```

## SSRF

SSRF probes are disabled unless an explicit HTTPS callback URL is supplied using `--ssrf-callback`. Use a callback endpoint you own and can inspect. The scanner sends that URL only as a parameter value to the in-scope API; it does not probe cloud metadata, loopback, or private network addresses.

A response status is not proof of SSRF. Confirm an outbound request in the callback service's logs and correlate a unique token/timestamp before treating the result as confirmed. Current CLI findings remain `suspected` unless independently verified.

## Finding confidence

The report records a `confidence` field. Current heuristic checks default to `suspected`; HTTP 200, 201, or 204 alone must not be treated as proof of authorization bypass, SSRF, mass assignment, or unrestricted resource consumption. The scanner does not currently produce an automated `confirmed` confidence result.

## Controlled integration tests

The test suite starts local HTTP servers bound to loopback. It verifies a successful health request, same-origin handling, request budget enforcement, and blocking a redirect to a second local server. These tests do not contact external hosts or test a production system.
