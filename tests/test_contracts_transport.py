import json

import pytest

from apipentest.contracts import load_contracts, execute_contracts
from apipentest.scope import ScopePolicy
from apipentest.transport import HttpTransport, RequestState


def _policy():
    return ScopePolicy(
        origins=(("https", "api.example.test", 443),),
        path_allow=("/v1/",),
        methods=("GET", "POST"),
        max_requests=20,
    )


def test_transport_rejects_out_of_scope_and_exhausted_budget_without_network():
    state = RequestState(scope_origin=("https", "api.example.test", 443), request_budget=1)
    transport = HttpTransport(state)
    assert transport.request("https://other.example.test/v1", delay=0)[0] == 0
    assert state.request_count == 0
    state.request_count = 1
    assert transport.request("https://api.example.test/v1", delay=0)[2] == "request budget exhausted"


def test_contract_loader_resolves_headers_only_from_environment(tmp_path):
    path = tmp_path / "contracts.json"
    path.write_text(json.dumps({
        "version": 1,
        "identities": {"alice": {"headers_env": "ALICE_HEADERS"}, "bob": {"headers_env": "BOB_HEADERS"}},
        "api1": [{"id": "owner-boundary", "identity": "alice", "object_owner_identity": "bob",
                  "owner_path": "/v1/objects/42", "object_id_field": "id",
                  "path": "/v1/objects/{object_id}", "expected_status": [403, 404]}],
    }), encoding="utf-8")
    loaded = load_contracts(path, {"ALICE_HEADERS": '{"Authorization":"Bearer test-secret"}', "BOB_HEADERS": '{"Authorization":"Bearer owner-secret"}'})
    assert loaded["identities"]["alice"]["Authorization"] == "Bearer test-secret"
    assert "test-secret" not in path.read_text(encoding="utf-8")


def test_contract_runner_enforces_scope_active_opt_in_and_api6_api10(tmp_path):
    path = tmp_path / "contracts.json"
    path.write_text(json.dumps({
        "version": 1,
        "max_requests": 10,
        "identities": {"alice": {"headers_env": "ALICE_HEADERS"}},
        "api6": [{"id": "create-once", "identity": "alice", "path": "/v1/orders",
                  "method": "POST", "body": {"sku": "demo"}, "idempotency_key": "fixture-key",
                  "expected_status": [201]}],
        "api10": [{"id": "upstream-allowlist", "identity": "alice", "path": "/v1/proxy",
                   "method": "GET", "allowed_fields": ["id", "status"], "expected_status": [200]}],
    }), encoding="utf-8")
    contract = load_contracts(path, {"ALICE_HEADERS": "{}"})
    calls = []

    def request(url, method, headers, body):
        calls.append((url, method, headers, body))
        if url.endswith("/orders"):
            return 201, {}, '{"id":"o-1"}', None
        return 200, {}, '{"id":"x","status":"ok"}', None

    with pytest.raises(ValueError, match="active-probe"):
        execute_contracts(contract, "https://api.example.test", _policy(), request)
    result = execute_contracts(contract, "https://api.example.test", _policy(), request, allow_active=True)
    assert result["passed"]
    assert result["request_count"] == 3
    assert calls[0][2]["Idempotency-Key"] == calls[1][2]["Idempotency-Key"]


def test_contract_runner_fails_api10_unexpected_upstream_fields(tmp_path):
    path = tmp_path / "contracts.json"
    path.write_text(json.dumps({
        "version": 1,
        "identities": {"alice": {"headers_env": "ALICE_HEADERS"}},
        "api10": [{"id": "proxy-schema", "identity": "alice", "path": "/v1/proxy",
                   "allowed_fields": ["id"], "expected_status": [200]}],
    }), encoding="utf-8")
    contract = load_contracts(path, {"ALICE_HEADERS": "{}"})
    result = execute_contracts(
        contract, "https://api.example.test", _policy(),
        lambda *_args: (200, {}, '{"id":"x","internal_debug":true}', None),
    )
    assert not result["passed"]


def test_api1_contract_discovers_owner_object_then_tests_as_other_identity(tmp_path):
    path = tmp_path / "api1.json"
    path.write_text(json.dumps({
        "version": 1,
        "identities": {"caller": {"headers_env": "CALLER_HEADERS"},
                       "owner": {"headers_env": "OWNER_HEADERS"}},
        "api1": [{"id": "cross-owner-read", "identity": "caller",
                  "object_owner_identity": "owner", "owner_path": "/v1/objects/owned",
                  "object_id_field": "id", "path": "/v1/objects/{object_id}",
                  "expected_owner_status": [200], "expected_status": [403, 404]}],
    }), encoding="utf-8")
    contract = load_contracts(path, {"CALLER_HEADERS": '{"X-Identity":"caller"}',
                                     "OWNER_HEADERS": '{"X-Identity":"owner"}'})
    calls = []

    def request(url, method, headers, body):
        calls.append((url, headers))
        if headers["X-Identity"] == "owner":
            return 200, {}, '{"id":"owned-7"}', None
        return 403, {}, "forbidden", None

    result = execute_contracts(contract, "https://api.example.test", _policy(), request)
    assert result["passed"]
    assert calls[0][1]["X-Identity"] == "owner"
    assert calls[1][0].endswith("/v1/objects/owned-7")
    assert calls[1][1]["X-Identity"] == "caller"
