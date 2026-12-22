# Application-specific test contracts

The modular scanner supports an optional contract manifest for API1–API5, API6 and API10.
The file defines test identities by **environment-variable name**, never by storing bearer
tokens or credentials in the JSON. Each referenced variable must contain a JSON object of
HTTP headers. Do not put secrets in the manifest, source control, command-line arguments,
or report evidence.

Example environment setup (use a secret manager in CI):

```bash
export API_ANON_HEADERS_JSON='{}'
export API_USER_A_HEADERS_JSON='{"Authorization":"Bearer <fixture-user-a-token>"}'
export API_USER_B_HEADERS_JSON='{"Authorization":"Bearer <fixture-user-b-token>"}'
export API_ADMIN_HEADERS_JSON='{"Authorization":"Bearer <fixture-admin-token>"}'
```

Start from `examples/application-contracts.example.json` and replace every fixture path,
identity, expected status and response allowlist with the target application's approved
test contract. The `object_owner_identity` field records the owner context for an API1
case; the path must identify a seeded object owned by that identity. The scanner does not
discover object ownership automatically.

Run only against a disposable, explicitly authorized test API:

```bash
api-pentest --url https://api.example.test \
  --authorization-manifest ./authorization.json \
  --contract-manifest ./application-contracts.json \
  --max-requests 80 --delay 0.5 --yes
```

The authorization manifest must allow every contract path and method. State-changing
methods require `--enable-active-probes` and must be covered by explicit authorization.
The request budget is bounded by the smallest of the CLI, authorization manifest and
contract limits.

## Coverage and interpretation

- API1–API5 cases submit the configured identity to the configured route and compare the
  observed HTTP status with the expected status list. They are application-specific
  regression contracts, not a generic proof that all object/property/function boundaries
  are secure.
- API4 can repeat a bounded request up to 50 times to exercise a fixture rate limit.
- API6 repeats the same request with the same idempotency key and, by default, expects
  equivalent response bodies. For stateful workflows, add `verification_path`,
  `verification_field` and `expected_value`; the scanner then performs a scoped GET
  after the replay and checks the persisted business state. Set `verification_identity`
  only when the verification read must use a different configured identity.
- API10 supports both the legacy `allowed_fields` string list (applied to every object
  level) and path-specific allowlists. Path-specific policies use `# Application-specific test contracts

The modular scanner supports an optional contract manifest for API1–API5, API6 and API10.
The file defines test identities by **environment-variable name**, never by storing bearer
tokens or credentials in the JSON. Each referenced variable must contain a JSON object of
HTTP headers. Do not put secrets in the manifest, source control, command-line arguments,
or report evidence.

Example environment setup (use a secret manager in CI):

```bash
export API_ANON_HEADERS_JSON='{}'
export API_USER_A_HEADERS_JSON='{"Authorization":"Bearer <fixture-user-a-token>"}'
export API_USER_B_HEADERS_JSON='{"Authorization":"Bearer <fixture-user-b-token>"}'
export API_ADMIN_HEADERS_JSON='{"Authorization":"Bearer <fixture-admin-token>"}'
```

Start from `examples/application-contracts.example.json` and replace every fixture path,
identity, expected status and response allowlist with the target application's approved
test contract. The `object_owner_identity` field records the owner context for an API1
case; the path must identify a seeded object owned by that identity. The scanner does not
discover object ownership automatically.

Run only against a disposable, explicitly authorized test API:

```bash
api-pentest --url https://api.example.test \
  --authorization-manifest ./authorization.json \
  --contract-manifest ./application-contracts.json \
  --max-requests 80 --delay 0.5 --yes
```

The authorization manifest must allow every contract path and method. State-changing
methods require `--enable-active-probes` and must be covered by explicit authorization.
The request budget is bounded by the smallest of the CLI, authorization manifest and
contract limits.

## Coverage and interpretation

- API1–API5 cases submit the configured identity to the configured route and compare the
  observed HTTP status with the expected status list. They are application-specific
  regression contracts, not a generic proof that all object/property/function boundaries
  are secure.
- API4 can repeat a bounded request up to 50 times to exercise a fixture rate limit.
- API6 repeats the same request with the same idempotency key and, by default, expects
  equivalent response bodies. For stateful workflows, add `verification_path`,
  `verification_field` and `expected_value`; the scanner then performs a scoped GET
  after the replay and checks the persisted business state. Set `verification_identity`
  only when the verification read must use a different configured identity.
 for the root,
  `$.profile` for a nested object, and `$.items[]` for each object in an array. Every
  object encountered must have an explicit policy entry; an unconfigured nested object
  fails closed. `required_fields` can be a top-level string list or a path-to-string-list
  object whose entries must be subsets of the corresponding allowlists. The response byte
  limit still applies. This validates the configured gateway/integration response; it does
  not inspect the internal upstream network or prove upstream TLS/authentication configuration.

All results include case identifiers, request counts and statuses; identity header values
and response bodies are not copied into the result summary. Use synthetic test data only.
