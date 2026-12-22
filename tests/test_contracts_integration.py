"""Offline controlled integration coverage for the application contract runner."""
import json

from apipentest.contracts import load_contracts, execute_contracts
from apipentest.scope import ScopePolicy


def test_controlled_fixture_covers_api1_through_api6_and_api10(tmp_path):
    manifest = {
        "version": 1,
        "max_requests": 30,
        "identities": {
            "owner": {"headers_env": "OWNER_HEADERS"},
            "caller": {"headers_env": "CALLER_HEADERS"},
            "user": {"headers_env": "USER_HEADERS"},
            "proxy": {"headers_env": "PROXY_HEADERS"},
        },
        "api1": [{
            "id": "cross-tenant-object-read",
            "identity": "caller",
            "object_owner_identity": "owner",
            "owner_path": "/fixture/objects/owned",
            "object_id_field": "id",
            "path": "/fixture/objects/{object_id}",
            "expected_owner_status": [200],
            "expected_status": [403],
        }],
        "api2": [{"id": "auth-boundary", "identity": "user", "path": "/fixture/auth", "expected_status": [200]}],
        "api3": [{"id": "response-fields", "identity": "user", "path": "/fixture/profile", "expected_status": [200]}],
        "api4": [{"id": "bounded-limit", "identity": "user", "path": "/fixture/limited", "max_requests": 2, "expected_status": [200]}],
        "api5": [{"id": "function-route", "identity": "user", "path": "/fixture/function", "expected_status": [200]}],
        "api6": [{
            "id": "order-flow",
            "identity": "user",
            "path": "/fixture/orders",
            "method": "POST",
            "body": {"sku": "fixture-item"},
            "idempotency_key": "fixture-order-1",
            "expected_status": [201],
            "verification_path": "/fixture/orders/order-1",
            "verification_field": "status",
            "expected_value": "confirmed",
        }],
        "api10": [{
            "id": "upstream-allowlist",
            "identity": "proxy",
            "path": "/fixture/upstream",
            "allowed_fields": ["id", "status", "profile"],
            "required_fields": ["id", "profile"],
            "expected_status": [200],
        }],
    }
    path = tmp_path / "controlled-integration.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    contract = load_contracts(path, {
        "OWNER_HEADERS": '{"X-Test-Identity":"owner"}',
        "CALLER_HEADERS": '{"X-Test-Identity":"caller"}',
        "USER_HEADERS": '{"X-Test-Identity":"user"}',
        "PROXY_HEADERS": '{"X-Test-Identity":"proxy"}',
    })
    policy = ScopePolicy(
        origins=(("https", "fixture.example.test", 443),),
        path_allow=("/fixture/",),
        methods=("GET", "POST", "PUT", "PATCH", "DELETE"),
        max_requests=30,
    )
    state = {"order_status": "confirmed"}
    calls = []

    def controlled_api(url, method, headers, body):
        from urllib.parse import urlsplit
        path_only = urlsplit(url).path
        identity = headers.get("X-Test-Identity")
        calls.append((path_only, method, identity, headers.get("Idempotency-Key")))
        if path_only == "/fixture/objects/owned":
            return (200, {}, '{"id":"object-7"}', None) if identity == "owner" else (403, {}, "forbidden", None)
        if path_only == "/fixture/objects/object-7":
            return (403, {}, "forbidden", None) if identity == "caller" else (404, {}, "not found", None)
        if path_only in ("/fixture/auth", "/fixture/profile", "/fixture/limited", "/fixture/function"):
            return 200, {}, '{"id":"ok"}', None
        if path_only == "/fixture/orders" and method == "POST":
            return 201, {}, '{"id":"order-1"}', None
        if path_only == "/fixture/orders/order-1" and method == "GET":
            return 200, {}, json.dumps({"status": state["order_status"]}), None
        if path_only == "/fixture/upstream":
            return 200, {}, '{"id":"u-1","profile":{"status":"ok"}}', None
        return 404, {}, "not found", None

    result = execute_contracts(
        contract, "https://fixture.example.test", policy, controlled_api,
        allow_active=True,
    )
    assert result["passed"]
    assert {item["category"] for item in result["results"]} == {
        "api1", "api2", "api3", "api4", "api5", "api6", "api10"
    }
    assert result["request_count"] == len(calls)
    assert result["request_count"] <= result["request_budget"]
    assert result["results"][0]["statuses"] == [200, 403]
    api6_result = next(item for item in result["results"] if item["category"] == "api6")
    assert api6_result["business_flow"]["state_matches"]
    assert [call[3] for call in calls if call[1] == "POST"] == ["fixture-order-1", "fixture-order-1"]
