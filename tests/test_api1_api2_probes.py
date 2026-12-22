from apipentest.probes.api1 import run_api1
from apipentest.probes.api2 import run_api2


def test_api1_uses_injected_transport_and_marks_status_only_as_suspected():
    calls, findings = [], []
    def request(url, method, headers, body):
        calls.append((url, method))
        return (200, {}, "same generic response", None)
    run_api1("https://api.test/v1/items/41", "GET", {}, None, request,
             lambda *args, **kwargs: findings.append((args, kwargs)),
             lambda *_: None)
    assert len(calls) == 1
    assert findings[0][1]["confidence"] == "suspected"


def test_api1_query_identifier_mutation_is_testable_without_network():
    calls = []
    run_api1("https://api.test/v1/items?id=7", "GET", {}, None,
             lambda url, *args: (calls.append(url) or (404, {}, "", None)),
             lambda *args, **kwargs: None, lambda *_: None)
    assert calls == ["https://api.test/v1/items?id=8"]


def test_api2_anonymous_and_forged_token_are_not_confirmed_by_status_alone():
    findings, calls = [], []
    headers = {"Authorization": "Bearer e30.eyJzdWIiOiIxIn0.signature"}
    def request(url, method, req_headers, body=None):
        calls.append((url, method, dict(req_headers)))
        return (200, {}, '{"message":"public landing page"}', None)
    run_api2("https://api.test/v1/profile", "GET", headers, None, request,
             lambda *args, **kwargs: findings.append((args, kwargs)),
             lambda *_: None, lambda *_: None)
    assert len(findings) == 3  # anonymous, forged JWT and generic admin-route status
    assert all(kwargs["confidence"] == "suspected" for _, kwargs in findings)
    assert calls[0][2] == {}
    assert calls[1][2]["Authorization"].startswith("Bearer ")


def test_api2_skips_jwt_forgery_without_bearer_token():
    calls = []
    run_api2("https://api.test/v1/profile", "GET", {}, None,
             lambda *args: (calls.append(args) or (401, {}, "", None)),
             lambda *args, **kwargs: None, lambda *_: None, lambda *_: None)
    assert len(calls) == 6
