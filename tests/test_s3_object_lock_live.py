"""Opt-in real AWS S3 Object Lock integration test.

Set APIPENTEST_S3_TEST_BUCKET and provide AWS credentials through the standard
boto3 credential chain. This test writes an immutable COMPLIANCE object; it does
not delete the object after upload.
"""
import hashlib
import json
import os
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from apipentest.evidence import EvidenceLedger, verify_report
from apipentest.evidence_export import export_s3_object_lock


def test_live_s3_object_lock_retains_verified_report(tmp_path):
    bucket = os.getenv("APIPENTEST_S3_TEST_BUCKET")
    if not bucket:
        pytest.skip("APIPENTEST_S3_TEST_BUCKET is not configured")
    pytest.importorskip("boto3")
    import boto3 as boto3_module

    ledger = EvidenceLedger()
    ledger.add({
        "severity": "info",
        "title": "S3 Object Lock integration fixture",
        "detail": "Synthetic test evidence only",
        "evidence": "live retention preflight",
        "confidence": "info",
    })
    report = {"findings": ledger.records, "format": "api-pentest-report-v1"}
    report["report_sha256"] = hashlib.sha256(
        json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    report_path = tmp_path / "live-evidence-report.json"
    report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")

    prefix = os.getenv("APIPENTEST_S3_TEST_PREFIX", "apipentest-live-tests").strip("/")
    key = f"{prefix}/{uuid.uuid4().hex}.json"
    retention_days = int(os.getenv("APIPENTEST_S3_RETENTION_DAYS", "1"))
    if not 1 <= retention_days <= 365:
        pytest.fail("APIPENTEST_S3_RETENTION_DAYS must be between 1 and 365")
    retain_until = (datetime.now(timezone.utc) + timedelta(days=retention_days)).isoformat()
    client = boto3_module.client("s3")
    result = export_s3_object_lock(
        str(report_path), bucket, key, retain_until,
        mode="COMPLIANCE", client=client,
    )
    assert result["version_id"]
    assert result["retention_mode"] == "COMPLIANCE"
    assert result["sha256"] == hashlib.sha256(report_path.read_bytes()).hexdigest()

    stored = client.head_object(
        Bucket=bucket, Key=key, VersionId=result["version_id"]
    )
    assert stored["ObjectLockMode"] == "COMPLIANCE"
    assert stored["ObjectLockRetainUntilDate"] > datetime.now(timezone.utc)
    assert stored["Metadata"]["sha256"] == result["sha256"]
    assert stored["ContentLength"] == report_path.stat().st_size

    # Retrieve the exact immutable version, not merely the current key, and verify
    # both byte-for-byte equality and the report's internal evidence hash chain.
    retrieved = client.get_object(
        Bucket=bucket, Key=key, VersionId=result["version_id"]
    )
    try:
        stored_bytes = retrieved["Body"].read()
    finally:
        retrieved["Body"].close()

    original_bytes = report_path.read_bytes()
    assert stored_bytes == original_bytes
    assert hashlib.sha256(stored_bytes).hexdigest() == result["sha256"]
    retrieved_report = json.loads(stored_bytes)
    assert verify_report(retrieved_report)
    assert retrieved_report == report
