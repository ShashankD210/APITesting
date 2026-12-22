import hashlib
import json
from datetime import datetime, timedelta, timezone

import pytest

from apipentest.evidence_export import export_s3_object_lock


class FakeS3:
    def __init__(self, lock=True, versioned=True):
        self.lock = lock
        self.versioned = versioned
        self.upload = None

    def get_object_lock_configuration(self, **_kwargs):
        return {"ObjectLockConfiguration": {"ObjectLockEnabled": "Enabled" if self.lock else "Disabled"}}

    def get_bucket_versioning(self, **_kwargs):
        return {"Status": "Enabled" if self.versioned else "Suspended"}

    def put_object(self, **kwargs):
        self.upload = kwargs
        return {"VersionId": "fixture-version-1"}


def _valid_report():
    report = {"findings": []}
    payload = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    report["report_sha256"] = hashlib.sha256(payload).hexdigest()
    return json.dumps(report, sort_keys=True, separators=(",", ":"))


def test_s3_object_lock_export_checks_bucket_and_records_digest(tmp_path):
    report = tmp_path / "report.json"
    report.write_text(_valid_report(), encoding="utf-8")
    client = FakeS3()
    retain = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
    result = export_s3_object_lock(str(report), "evidence-bucket", "assessments/a.json", retain, client=client)
    assert result["version_id"] == "fixture-version-1"
    assert len(result["sha256"]) == 64
    assert client.upload["ObjectLockMode"] == "COMPLIANCE"


@pytest.mark.parametrize("client, message", [
    (FakeS3(lock=False), "Object Lock"),
    (FakeS3(versioned=False), "versioning"),
])
def test_s3_export_rejects_bucket_without_retention_controls(tmp_path, client, message):
    report = tmp_path / "report.json"
    report.write_text(_valid_report(), encoding="utf-8")
    retain = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
    with pytest.raises(ValueError, match=message):
        export_s3_object_lock(str(report), "bucket", "key.json", retain, client=client)


def test_s3_export_rejects_invalid_or_tampered_report(tmp_path):
    report = tmp_path / "report.json"
    report.write_text('{"findings":[],"report_sha256":"invalid"}', encoding="utf-8")
    retain = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
    with pytest.raises(ValueError, match="verification failed"):
        export_s3_object_lock(str(report), "bucket", "key.json", retain, client=FakeS3())
