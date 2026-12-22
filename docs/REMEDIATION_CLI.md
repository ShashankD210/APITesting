# Remediation CLI

The assessment CLI can write findings to a private SQLite database with `--history-db`.
Install the project, then inspect the database:

```bash
api-pentest-remediation --db ./private-assessments.sqlite3 assessments
api-pentest-remediation --db ./private-assessments.sqlite3 findings ASSESSMENT_ID
api-pentest-remediation --db ./private-assessments.sqlite3 audit ASSESSMENT_ID
api-pentest-remediation --db ./private-assessments.sqlite3 remediations ASSESSMENT_ID
```

Each finding is assigned a stable SHA-256 fingerprint based on its normalized finding
content (volatile timestamps and evidence-chain fields are excluded). Append a status
event using the exact fingerprint returned by `findings`:

```bash
api-pentest-remediation --db ./private-assessments.sqlite3 set ASSESSMENT_ID FINDING_SHA256 \
  --status in-progress --owner security-team --due-date 2027-01-31 \
  --actor analyst@example.invalid --note "Fix is being implemented"
api-pentest-remediation --db ./private-assessments.sqlite3 remediation-history ASSESSMENT_ID FINDING_SHA256
```

Allowed states: `open`, `accepted-risk`, `in-progress`, `remediated`, `verified`.
Every update is appended; the current state is the latest event. The database verifies
that a finding belongs to the selected assessment and validates dates and status values.

## Storage limitation

SQLite append-only event rows are an application convention, not tamper-proof immutability.
Anyone with write access to the database can alter or delete records. Restrict filesystem
permissions, encrypt backups, export signed evidence to independently administered
retention-locked/WORM storage, and periodically test restore and integrity procedures.
Do not store API credentials or raw secrets in notes.
