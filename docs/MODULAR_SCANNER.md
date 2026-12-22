# Modular scanner and controlled contracts

## Extracted components

- `apipentest.transport`: injectable HTTP transport, scoped redirect policy, retries and
  request-budget accounting. The legacy CLI calls this module through a compatibility
  wrapper; output formats and existing module entry points remain stable.
- `apipentest.probes.api3`: pure, independently tested JSON response-field analysis. The legacy CLI now delegates API3 field inspection to this module; transport and presentation remain in the CLI adapter.
- `apipentest.probes.api1` and `apipentest.probes.api2`: dependency-injected BOLA and authentication probe logic. Network requests are supplied by the CLI adapter, so manifest scope and request budgets remain centralized.
- `apipentest.probes.api4` and `apipentest.probes.api5`: dependency-injected rate-limit observation and function-level authorization probes. API4 is read-only and bounded; API5 remains disabled unless explicit active-probe opt-in is set. Both use the shared scoped transport.
- `apipentest.contracts`: versioned application-specific identity and API1–API5/API6/API10
  contract loader and bounded executor. API6 can verify persisted business state after an
  idempotency replay; API10 recursively enforces response-field allowlists and byte limits.
- `tests/test_contracts_integration.py`: offline controlled fixture integration coverage for
  API1–API6 and API10 using injected identities, scope policy and request transport.
- `apipentest.evidence_export`: S3 Object Lock export adapter with bucket lock/versioning
  checks, SHA-256 checksum and retention mode.
- `apipentest.evidence`: sanitized hash-chained evidence and report verification.
- `apipentest.history`: local SQLite assessment and remediation history.

The older API-specific probe functions remain in `src/api_pentest.py`. Transport has been
extracted, but complete extraction of every probe into independent API modules is still
outstanding. This is intentionally incremental to avoid changing probe semantics without
tests for each routine.

## Contract manifests

See [APPLICATION_CONTRACTS.md](APPLICATION_CONTRACTS.md) and
`examples/application-contracts.example.json`. Credentials are loaded only from
environment variables; no secret values belong in the JSON manifest.

## Retention-locked evidence

See `apipentest.evidence_export.export_s3_object_lock`. It verifies the report SHA-256 and evidence chain before upload, and requires a bucket
with S3 Object Lock enabled and versioning enabled. COMPLIANCE mode is the default. Configure
separate IAM administration, retention/legal-hold policy, encryption, logging, and recovery.
The adapter does not provision the bucket or IAM policy and must be validated in a dedicated
test account before use. SQLite is not an immutable evidence store.

A real AWS integration test is available as `tests/test_s3_object_lock_live.py`. Run it only
with `APIPENTEST_S3_TEST_BUCKET` set and AWS credentials supplied through the standard
boto3 credential chain. It creates an immutable COMPLIANCE object under the configured
prefix; it deliberately does not delete that object. Set `APIPENTEST_S3_TEST_PREFIX` and
`APIPENTEST_S3_RETENTION_DAYS` as needed. The test is skipped when no bucket is configured.

## Release and governance

The release workflow still needs a controlled TestPyPI execution after the TestPyPI
Trusted Publisher is configured. GitHub main branch protection is an administrator-side
setting; the repository was last observed unprotected.
