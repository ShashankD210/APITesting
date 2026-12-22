# Repository governance and security operating model

## Protected branch policy

Configure a GitHub ruleset or branch protection rule for `main` in repository Settings. This repository file is guidance only; committing it does not activate GitHub enforcement.

Required policy:
- Require pull requests; prohibit direct pushes and force pushes.
- Require the CI jobs **Python 3.9**, **Python 3.10**, **Python 3.11**, **Python 3.12**, **Python 3.13**, **Static security checks**, and **SBOM generation**, and **CodeQL**.
- Require the branch to be up to date before merge.
- Require at least one independent approval where team size permits; dismiss stale approvals after new commits.
- Require conversation resolution.
- Block deletion of `main`; restrict bypass to named emergency administrators and audit every bypass.
- Keep administrator enforcement enabled where available.

The repository's current CI workflow uses the above job names. Confirm the exact check names shown by GitHub before saving the ruleset. The GitHub connection used for this change may not have administration permission to create the ruleset.

## Secure contribution and release process

1. Work on a short-lived feature branch and submit a pull request.
2. Run lint, unit/integration tests, distribution build, Bandit and pip-audit.
3. Review dependency and workflow changes; pin third-party actions to full commit SHAs before production use.
4. Generate an SPDX or CycloneDX SBOM for every release; retain it with the immutable release artifact.
5. Publish only from protected, reviewed release tags using PyPI Trusted Publishing (OIDC); do not store long-lived PyPI tokens.
6. Verify the published artifact by downloading it into a clean environment, checking hashes, installing it, and running smoke tests.

## Audit and evidence retention

For every assessment retain: authorization reference, approved target/scope, operator, tool version and commit, UTC start/end times, request count/budget, module selection, exceptions, findings with confidence and sanitized evidence, report hash, reviewer, remediation owner, and retest result.

Do not store bearer tokens, API keys, passwords, session cookies, personal data, or raw sensitive response bodies in reports. Redact secrets before retention. Apply a documented retention schedule and access controls; store evidence in an approved private location, not in the public repository. Record evidence access and deletion events.

## GRC control crosswalk (implementation aid, not certification)

| Framework | Relevant control areas | Evidence examples |
|---|---|---|
| ISO/IEC 27001:2022 | Risk assessment, secure development, access control, logging, supplier security, vulnerability management | Risk register, code review, CI logs, release approvals, access reviews |
| NIST CSF 2.0 | Govern, Identify, Protect, Detect, Respond, Recover | Governance policy, asset inventory, secure pipeline, findings, incident and recovery records |
| NIST SP 800-53 Rev. 5 | CM, AC, AU, SA, SI, RA control families | Configuration baselines, least privilege, audit records, SDLC evidence, vulnerability assessments |
| CIS Controls v8 | Inventory, secure configuration, account management, audit logs, vulnerability management, application security | Asset register, hardened runner configuration, access reviews, logs, remediation and test records |

Mappings are indicative and must be tailored to the organization's scope, risk assessment, Statement of Applicability, and control implementation. They do not establish compliance or certification.
