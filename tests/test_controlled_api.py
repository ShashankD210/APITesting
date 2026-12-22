"""Integration tests against a disposable multi-identity API fixture."""
import json
import urllib.request
import urllib.error
from tests.fixtures.controlled_api import ControlledAPI


def request(url, method="GET", token=None, payload=None, extra=None):
    headers = dict(extra or {})
    if token:
        headers["Authorization"] = "Bearer " + token
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=2) as response:
            return response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"{}")


def test_tenant_isolation_and_role_based_admin_access():
    api = ControlledAPI()
    try:
        status, data = request(api.url + "/objects/object-a", token="alice-token")
        assert status == 200 and data["owner_id"] == "alice"
        status, _ = request(api.url + "/objects/object-a", token="bob-token")
        assert status == 403
        status, _ = request(api.url + "/objects/object-admin", token="alice-token")
        assert status == 403
        status, admin_object = request(api.url + "/objects/object-admin", token="admin-token")
        assert status == 200 and admin_object["owner_id"] == "admin"
        status, _ = request(api.url + "/admin", token="alice-token")
        assert status == 403
        status, data = request(api.url + "/admin", token="admin-token")
        assert status == 200 and data["admin"] is True
        status, _ = request(api.url + "/profile")
        assert status == 401
        status, _ = request(api.url + "/profile", token="invalid-token")
        assert status == 401
    finally:
        api.close()


def test_business_flow_idempotency_and_fixture_reset():
    api = ControlledAPI()
    try:
        headers = {"Idempotency-Key": "test-key-1"}
        first, result1 = request(api.url + "/transfer", "POST", "alice-token", {"amount": 10}, headers)
        replay, result2 = request(api.url + "/transfer", "POST", "alice-token", {"amount": 10}, headers)
        assert first == 201 and replay == 200 and result1 == result2
        api.reset()
        assert api.transfers == {}
    finally:
        api.close()


def test_mass_assignment_privileged_role_is_not_applied():
    api = ControlledAPI()
    try:
        status, data = request(api.url + "/profile", "POST", "alice-token", {"role": "admin"})
        assert status == 200 and data["role"] == "user"
    finally:
        api.close()

def test_api4_rate_limit_and_api10_upstream_schema_validation():
    from apipentest.checks import validate_upstream_payload
    api = ControlledAPI()
    try:
        statuses = [request(api.url + "/limited", token="alice-token")[0] for _ in range(7)]
        assert 429 in statuses
        status, upstream = request(api.url + "/upstream", token="alice-token")
        assert status == 200
        assert not validate_upstream_payload(json.dumps(upstream), ["id", "status"])
    finally:
        api.close()
