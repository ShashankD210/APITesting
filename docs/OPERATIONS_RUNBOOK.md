# Operational, deployment and incident-response runbook

## 1. Before an assessment

1. Obtain written authorization from the system owner and identify the authorized environment.
2. Create a manifest from `examples/authorization-manifest.example.json`; replace the example origin and paths with approved values.
3. Ensure the manifest explicitly sets `authorized: true`, restricts paths and methods, and sets a request budget no higher than the signed authorization.
4. Use test accounts with least privilege. Never place credentials in target URLs, manifests, source control, or report evidence.
5. Prefer a staging or disposable fixture. Do not enable active write probes against production.
6. Confirm the scanner version, commit, module selection, timeout, delay, and maximum request count.

Example:

```bash
api-pentest --url https://api.example.test/v1/health \
  --authorization-manifest ./authorization.json \
  --max-requests 80 --delay 0.5 --modules bola auth excess ratelimit funcauth \
  --output assessment.json --history-db ./private-assessments.sqlite3
```

The manifest is an authorization boundary enforced for each request, including redirects. It does not itself prove that the operator has legal authorization; retain the signed approval separately.

## 2. Authorization manifest

- `authorized` must be the literal JSON boolean `true`.
- `origin` is an exact HTTP(S) origin, including a non-default port when applicable.
- `paths` is a non-empty list of allowed path prefixes.
- `exclude_paths` is a list of path patterns denied even if they match an allowed prefix.
- `methods` is an explicit method allowlist. Keep it to GET/HEAD/OPTIONS unless the approval expressly permits writes.
- `max_requests` is 1–500. The effective budget is the lower of the manifest and CLI budgets.

Do not use wildcard origins. Redirects must remain inside the authorized origin and path/method scope.

## 3. Evidence and reporting

- Findings are sanitized and linked using a SHA-256 evidence chain.
- JSON reports preserve chain order and include a report SHA-256.
- Verify a report after transfer or before audit acceptance:

```bash
api-pentest --verify-report assessment.json
```

- Persistent assessment history is optional: use `--history-db` and keep the SQLite database in an encrypted, access-controlled private location.
- Reports and history may still contain operationally sensitive data. Restrict access, encrypt at rest, back up according to policy, and redact before sharing.
- Record authorization, operator, target scope, commit, request count, module outcomes, reviewer, remediation owner, retest result, and retention expiry.

## 4. Remediation lifecycle

Use finding states: `open`, `accepted-risk`, `in-progress`, `remediated`, and `verified`. Assign an owner and due date. A finding is not closed by a code change alone: require a retest with reproducible evidence. Preserve the original finding and link the retest rather than overwriting audit history.

## 5. Incident response

Stop the scan immediately if:
- traffic leaves the authorized origin/path/method scope;
- unexpected state changes, service degradation, data exposure, or rate-limit alarms occur;
- credentials or personal data appear in output;
- the request budget or time window is exceeded.

Then:
1. Stop the process and revoke/rotate exposed credentials.
2. Notify the system owner and security incident contact using the approved channel.
3. Preserve sanitized logs, exact tool version/commit, timestamps, and request counts.
4. Do not continue testing until the owner explicitly re-authorizes it.
5. Assess impact, restore fixture/test data where applicable, and document containment and lessons learned.

## 6. Release and supply-chain verification

For every release:
1. Build wheel and source distribution in GitHub Actions.
2. Run Twine validation and install the wheel in a clean virtual environment.
3. Generate and retain the CycloneDX SBOM.
4. Create GitHub build provenance attestation for the distribution artifacts.
5. Verify artifact hashes and attestation before publication/use.
6. Publish only through the protected PyPI environment using OIDC Trusted Publishing.
7. Retain release artifacts, SBOM, attestation, CI run URL, and approval record.

Configure the PyPI trusted publisher to match this repository, the `Publish to PyPI` workflow, and the `pypi` environment. Workflow configuration alone does not create the PyPI-side trust relationship.

## 7. GitHub main branch protection

In repository Settings -> Rules -> Rulesets, create an active branch ruleset targeting `main`:
- Require pull requests before merging.
- Require status checks: `Python 3.9`, `Python 3.10`, `Python 3.11`, `Python 3.12`, `Python 3.13`, `Static security checks`, and `SBOM generation`, and `CodeQL`.
- Require branches to be up to date.
- Require conversation resolution.
- Block force pushes and branch deletion.
- Restrict bypass to documented emergency administrators.
- Require code owner review if an independent CODEOWNER is available.

The GitHub connection used by the automation cannot access the repository administration endpoint. A repository administrator must activate and verify this ruleset; a workflow or documentation change cannot substitute for this setting.
