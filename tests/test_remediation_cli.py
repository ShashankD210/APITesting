import json

import pytest

from apipentest.history import (
    finding_fingerprint, list_assessment_findings, list_remediation_current,
    list_remediation_history, record_assessment, update_remediation,
)


def test_remediation_cli_data_layer_validates_assessment_and_finding(tmp_path):
    db = str(tmp_path / "history.sqlite3")
    findings = [{"severity": "high", "title": "Authorization gap", "timestamp": "2026-01-01T00:00:00Z"}]
    record_assessment(db, "assessment-1", "https://fixture.invalid", "1.0.1", 3,
                      "a" * 64, findings)
    item = list_assessment_findings(db, "assessment-1")[0]
    assert item["finding_hash"] == finding_fingerprint(findings[0])
    update_remediation(db, "assessment-1", item["finding_hash"], "in-progress",
                       owner="security", due_date="2027-01-31", actor="tester")
    update_remediation(db, "assessment-1", item["finding_hash"], "verified",
                       owner="security", actor="tester", note="Retest passed")
    assert list_remediation_current(db, "assessment-1")[0]["status"] == "verified"
    assert len(list_remediation_history(db, "assessment-1", item["finding_hash"])) == 2


def test_remediation_rejects_unknown_finding_and_invalid_due_date(tmp_path):
    db = str(tmp_path / "history.sqlite3")
    record_assessment(db, "assessment-1", "https://fixture.invalid", "1.0.1", 0,
                      "a" * 64, [{"title": "one"}])
    with pytest.raises(ValueError, match="finding_hash"):
        update_remediation(db, "assessment-1", "0" * 64, "open")
    known = list_assessment_findings(db, "assessment-1")[0]["finding_hash"]
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        update_remediation(db, "assessment-1", known, "open", due_date="31-01-2027")
