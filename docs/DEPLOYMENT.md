# Release and deployment

## What is being deployed?

API PenTest Suite is a command-line Python package, not a web application or API server. It does not require a web-hosting platform. The intended production distribution is a versioned Python package and GitHub release artifacts.

## Continuous integration

The `CI and security checks` workflow runs on pushes and pull requests to `main`. It tests supported Python versions, runs Ruff, builds wheel/source distributions, and performs Bandit and dependency-audit checks.

## PyPI publishing

> Publishing is intentionally gated until the package name is registered and the trusted publisher is configured.

The `Publish to PyPI` workflow is configured to run only when a GitHub Release is published. It uses PyPI trusted publishing (OIDC); no long-lived PyPI token is stored in GitHub secrets.

Before the first release:

1. Create/claim the `api-pentest` project on PyPI, or adjust the package name and workflow URL to the chosen project name.
2. Configure a PyPI Trusted Publisher for this GitHub repository, workflow file `.github/workflows/publish.yml`, and environment `pypi`.
3. Create the GitHub Actions environment named `pypi`; require approval if appropriate.
4. Update `[project].version` in `pyproject.toml` and changelog before tagging a release.
5. Verify the built wheel and source archive in CI; publish a release only after security review.

The publish workflow has not been executed and publication is not enabled until the PyPI trusted publisher and environment are configured.

## Install from source

```bash
git clone https://github.com/ShashankD210/APITesting.git
cd APITesting
python -m pip install .
api-pentest --help
```

## Install from PyPI (after first successful publication)

```bash
python -m pip install api-pentest
api-pentest --help
```

## Operational controls

- Keep GitHub Actions permissions least-privilege.
- Protect `main` and require CI/security checks before merge.
- Do not commit scan reports, credentials, bearer tokens, or customer response bodies.
- Publish signed/tagged releases and retain build artifacts.
- Only run the scanner against explicitly authorized targets.


## Governance

See [Repository Governance](REPOSITORY_GOVERNANCE.md) for the required `main` branch protection checks, GitHub environment setup, and exact PyPI Trusted Publisher identity.
