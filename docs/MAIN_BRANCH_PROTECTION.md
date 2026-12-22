# Main branch protection administrator procedure

The last API inspection of `main` reported `protected: false`. The connected GitHub
integration does not have repository-administration write permission, so it cannot create
or activate the ruleset. A repository administrator must perform and verify these steps.

## Create a ruleset

In GitHub: Settings → Rules → Rulesets → New branch ruleset.

- Name: `Protect main`
- Enforcement status: `Active`
- Target branches: include `main`
- Require a pull request before merging.
- Require at least one approval if a second reviewer is available; otherwise document the
  compensating review process.
- Require conversation resolution.
- Require branches to be up to date before merging.
- Block force pushes and branch deletion.
- Do not permit bypass actors except a documented emergency break-glass role.

## Required status checks

Select the exact check names reported by the successful Actions runs:

- `Python 3.9`
- `Python 3.10`
- `Python 3.11`
- `Python 3.12`
- `Python 3.13`
- `Static security checks`
- `SBOM generation`
- `Analyze (python)` (CodeQL)
- `Analyze (actions)` (CodeQL)

Do not add a guessed check name. These are the current CodeQL check-run names observed
for the repository. Run a representative pull request after enabling the ruleset, inspect
its check-run names, and reconcile the required-check list if GitHub reports a missing or
stale context.

## Verification evidence

After activation, inspect Settings → Rules → Rulesets and the branch page for `main`.
The GitHub API should report `protected: true` and required status checks should be enabled.
Capture the ruleset URL, ruleset ID, target branch, required check names, enforcement mode,
administrator and verification timestamp in the repository governance record.

Do not mark this control complete until the administrator has confirmed that a test pull
request cannot merge while a required check is failing.
