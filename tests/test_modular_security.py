"""Unit tests for scope, evidence, API security predicates and audit history."""
import json

from apipentest.scope import load_manifest
from apipentest.evidence import EvidenceLedger
from apipentest.history import (record_assessment, list_assessments, update_remediation, list_audit_events, list_remediation_history, finding_fingerprint)
from apipentest.checks import (
    identity_object_access, auth_contract, property_allowlist,
    function_authorization, resource_budget, business_flow_replay,
    validate_upstream_payload,
)


def test_manifest_enforces_origin_path_method_and_budget(tmp_path):
    manifest = {
        "authorized": True,
        "targets": [{
            "origin": "https://api.example.test",
            "paths": ["/v1/"],
            "exclude_paths": ["/v1/admin*"],
            "methods": ["GET", "HEAD"],
            "max_requests": 12,
        }],
    }
    path = tmp_path / "scope.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    policy = load_manifest(path, "https://api.example.test/v1/users")
    assert policy.allows("https://api.example.test/v1/users", "GET")
    assert not policy.allows("https://api.example.test/v1/admin/config", "GET")
    assert not policy.allows("https://api.example.test/v1/users", "DELETE")
    assert not policy.allows("https://other.example.test/v1/users", "GET")
    assert policy.max_requests == 12


def test_manifest_requires_explicit_authorization(tmp_path):
    path = tmp_path / "scope.json"
    path.write_text(json.dumps({"authorized": False, "targets": [{"origin": "https://api.example.test"}]}))
    try:
        load_manifest(path, "https://api.example.test/v1")
    except ValueError as exc:
        assert "authorized=true" in str(exc)
    else:
        raise AssertionError("unauthorized manifest was accepted")


def test_manifest_rejects_unsafe_budget(tmp_path):
    path = tmp_path / "scope.json"
    path.write_text(json.dumps({"authorized": True, "targets": [{"origin": "https://api.example.test", "max_requests": 501}]}))
    try:
        load_manifest(path, "https://api.example.test/")
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-range request budget accepted")


def test_evidence_redaction_and_hash_chain():
    ledger = EvidenceLedger()
    ledger.add({"severity": "high", "title": "token exposure", "detail": "review", "evidence": "Authorization: Bearer secretvalue"})
    ledger.add({"severity": "medium", "title": "other", "detail": "ok", "evidence": "none"})
    assert ledger.verify()
    assert "secretvalue" not in ledger.records[0]["evidence"]
    ledger.records[0]["detail"] = "tampered"
    assert not ledger.verify()


def test_identity_and_authentication_contracts():
    assert identity_object_access(101, 202, 200, '{"owner_id":101}')
    assert not identity_object_access(101, 101, 200, '{"owner_id":101}')
    assert not identity_object_access(101, 202, 200, '{"owner_id":202}')
    assert auth_contract(401, 403, 200)
    assert not auth_contract(200, 403, 200)
    assert property_allowlist({"role":"user"}, {"role":"admin"}, ["role"])
    assert function_authorization(403, False)
    assert not function_authorization(200, False)
    assert resource_budget(9, 10)
    assert not resource_budget(11, 10)


def test_api6_replay_and_api10_upstream_contracts():
    assert business_flow_replay(201, 200, True)
    assert not business_flow_replay(201, 201, False)
    assert validate_upstream_payload('{"id":"abc","status":"ok"}', ["id", "status"])
    assert not validate_upstream_payload('{"id":"abc","isAdmin":true}', ["id", "status"])
    assert not validate_upstream_payload('{"id":"x"}', ["id"], max_bytes=3)


def test_sqlite_assessment_history(tmp_path):
    db = tmp_path / "history.sqlite3"
    record_assessment(str(db), "assessment-1", "https://api.example.test", "1.0.1", 4, "a" * 64, [])
    rows = list_assessments(str(db))
    assert len(rows) == 1
    assert rows[0]["assessment_id"] == "assessment-1"
    assert rows[0]["request_count"] == 4

def test_report_hash_and_evidence_chain_verification():
    from apipentest.evidence import verify_report
    ledger = EvidenceLedger()
    findings = [ledger.add({"severity": "info", "title": "safe", "detail": "test", "evidence": "none"})]
    report = {"findings": findings, "evidence_chain_valid": ledger.verify(), "request_count": 1}
    import hashlib
    payload = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    report["report_sha256"] = hashlib.sha256(payload).hexdigest()
    assert verify_report(report)
    report["request_count"] = 2
    assert not verify_report(report)

def test_manifest_does_not_cross_combine_paths_between_origins(tmp_path):
    manifest = {
        "authorized": True,
        "targets": [
            {"origin": "https://one.example.test", "paths": ["/one/"], "methods": ["GET"]},
            {"origin": "https://two.example.test", "paths": ["/two/"], "methods": ["GET"]},
        ],
    }
    path = tmp_path / "multi.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    policy = load_manifest(path, "https://one.example.test/one/resource")
    assert policy.allows("https://one.example.test/one/resource", "GET")
    assert not policy.allows("https://one.example.test/two/resource", "GET")
    assert not policy.allows("https://two.example.test/one/resource", "GET")
    assert policy.allows("https://two.example.test/two/resource", "GET")


def test_manifest_blocks_encoded_path_traversal(tmp_path):
    manifest = {"authorized": True, "targets": [{"origin": "https://api.example.test", "paths": ["/v1/"], "methods": ["GET"]}]}
    path = tmp_path / "scope.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    policy = load_manifest(path, "https://api.example.test/v1/users")
    assert not policy.allows("https://api.example.test/v1/%2e%2e/admin", "GET")

def test_remediation_and_assessment_audit_events(tmp_path):
    db = tmp_path / "audit.sqlite3"
    record_assessment(str(db), "assessment-2", "https://api.example.test", "1.0.1",
                      3, "b" * 64, [{"title": "authorization finding", "severity": "high"}], metadata={"modules": ["auth"]}, actor="security-reviewer")
    update_remediation(str(db), "assessment-2", finding_fingerprint({"title": "authorization finding", "severity": "high"}), "in-progress",
                       owner="api-team", due_date="2027-01-15", note="Patch authorization check",
                       actor="reviewer")
    update_remediation(str(db), "assessment-2", finding_fingerprint({"title": "authorization finding", "severity": "high"}), "verified",
                       owner="api-team", note="Retest passed", actor="reviewer")
    events = list_audit_events(str(db), "assessment-2")
    remediation = list_remediation_history(str(db), "assessment-2", finding_fingerprint({"title": "authorization finding", "severity": "high"}))
    assert events[0]["event_type"] == "assessment_recorded"
    assert events[0]["actor"] == "security-reviewer"
    assert [item["status"] for item in remediation] == ["in-progress", "verified"]
    assert list_assessments(str(db))[0]["metadata_json"]
