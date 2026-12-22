# Controlled release verification

## TestPyPI publisher setup

Before running the manual test, configure a Trusted Publisher in the TestPyPI project
settings for package `api-pentest` with:

- Owner: `ShashankD210`
- Repository: `APITesting`
- Workflow filename: `publish.yml`
- Environment: `testpypi`

Also configure the production PyPI Trusted Publisher with the same owner/repository/workflow
and environment `pypi`. Do not create or store API tokens for these publishers.

## Execute a non-production release test

After this workflow change is merged to `main`:

1. Open Actions → Publish to PyPI → Run workflow.
2. Select `main`.
3. Leave `publish_to_testpypi` false for a build-and-attestation-only dry run.
4. To exercise OIDC publishing, select true only after TestPyPI Trusted Publisher is configured.
5. Confirm the build, Twine validation, wheel install/smoke test, SBOM upload, provenance
   attestation, `gh attestation verify`, and TestPyPI publication jobs all succeed.
6. Install the published test package in a clean environment and run
   `api-pentest --modules-info`.
7. Record the workflow run URL, release version, wheel SHA-256, SBOM artifact and attestation
   verification result in the release evidence record.

The manual TestPyPI path is deliberately separate from the production PyPI release path.
A manual dispatch cannot publish to production PyPI. A GitHub release event can publish to
production PyPI only after the `pypi` environment and production Trusted Publisher are
configured.

No TestPyPI or production publication is performed by merging this workflow change.
