# Repository governance and release configuration

## Branch protection for `main`

The repository currently has no active branch protection rule. The connected GitHub integration cannot read or change branch-protection settings because its installation does not have the required administration permission. Apply this configuration from the repository owner account.

1. Open **Settings → Branches → Add branch protection rule**.
2. Set branch name pattern to `main`.
3. Enable **Require a pull request before merging**.
4. Require at least one approval where a second reviewer is available; dismiss stale approvals.
5. Enable **Require status checks to pass before merging** and **Require branches to be up to date before merging**.
6. Select these checks after they have appeared on a recent PR:
   - `Python 3.9`
   - `Python 3.10`
   - `Python 3.11`
   - `Python 3.12`
   - `Python 3.13`
   - `Static security checks`
7. Enable **Require conversation resolution**.
8. Keep force pushes and branch deletion disabled. Enable **Do not allow bypassing** if the repository's maintenance model permits it.
9. Save and verify the rule by reading the branch protection page again.

GitHub requires repository administration or the custom repository-rules permission to manage branch protection. See [GitHub's branch protection guide](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule).

## PyPI Trusted Publishing

The release workflow is `.github/workflows/publish.yml`; it publishes package `api-pentest` using GitHub OIDC and a dedicated environment named `pypi`. The workflow intentionally does not use a long-lived PyPI API token. The OIDC permission is scoped to the publishing job, not the build job.

### Configure the PyPI publisher

For a new PyPI project, sign in to PyPI and open [Manage account → Publishing](https://pypi.org/manage/account/publishing/). Create a pending publisher with these exact values:

| Field | Value |
|---|---|
| PyPI project name | `api-pentest` |
| Owner | `ShashankD210` |
| Repository | `APITesting` |
| Workflow filename | `publish.yml` |
| Environment | `pypi` |

If the project already exists, configure the same publisher under that project's **Publishing** settings instead. PyPI documents this setup in [Adding a Trusted Publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).

### Configure the GitHub environment

In GitHub, open **Settings → Environments → New environment**, create `pypi`, and add required reviewers for manual release approval. Restrict deployment branches/tags to the release tag pattern used by the project. The publishing job waits for this environment before receiving its OIDC token.

### Release procedure

1. Merge the security and packaging pull requests after their required checks pass.
2. Confirm the PyPI project name is available or already owned by the intended publisher. Do not assume name availability from the workflow file.
3. Confirm the pending publisher and GitHub environment are configured.
4. Increment `[project].version` in `pyproject.toml` and update release notes.
5. Create a GitHub Release with a matching version tag (for example `v1.0.2` after incrementing the package version to `1.0.2`).
6. Confirm the release workflow builds the wheel and sdist, passes `twine check`, then publishes via OIDC.
7. Verify the published files and SHA256 hashes on the PyPI project page and install the release in a clean environment.

Do not publish the current `1.0.1` version as a new release without first checking whether that version is already present. Do not create a release until the PRs and required CI checks are green.

## Current execution boundary

The repository integration can modify source files and workflows but does not have repository-administration access to create branch-protection rules or GitHub environments. It also cannot create/configure PyPI account publishers or publish packages to PyPI. Those account-level setup steps must be completed by the repository/PyPI owner.
