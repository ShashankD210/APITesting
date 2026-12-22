from apipentest.probes.api4 import run_api4
from apipentest.probes.api5 import run_api5


def test_api4_refuses_non_read_methods_without_network():
    calls, warnings = [], []
    run_api4("https://api.test/items", "POST", {}, None,
             lambda *args, **kwargs: calls.append(args),
             lambda *args, **kwargs: None, lambda *_: None, warnings.append)
    assert calls == []
    assert warnings


def test_api4_stops_when_shared_transport_budget_is_exhausted():
    calls = []
    def request(*args, **kwargs):
        calls.append(args)
        return (0, {}, "request budget exhausted", None)
    warnings = []
    run_api4("https://api.test/items", "GET", {}, None, request,
             lambda *args, **kwargs: None, lambda *_: None, warnings.append)
    assert len(calls) == 1
    assert warnings


def test_api4_marks_unthrottled_burst_as_suspected_not_confirmed():
    findings = []
    run_api4("https://api.test/items", "GET", {}, None,
             lambda *args, **kwargs: (200, {}, "ok", None),
             lambda *args, **kwargs: findings.append((args, kwargs)),
             lambda *_: None, lambda *_: None, burst=5)
    assert len(findings) == 1
    assert findings[0][1]["confidence"] == "suspected"


def test_api5_active_methods_require_explicit_opt_in():
    calls, warnings = [], []
    run_api5("https://api.test/items", "GET", {}, None,
             lambda *args: calls.append(args), lambda *a, **k: None,
             lambda *_: None, lambda *_: None, warnings.append)
    assert calls == []
    assert warnings


def test_api5_enabled_sequence_uses_injected_request_function():
    calls, findings = [], []
    def request(url, method, headers, body=None):
        calls.append(method)
        return (200, {"Allow": "GET, OPTIONS"}, "ok", None)
    run_api5("https://api.test/items", "GET", {}, None, request,
             lambda *args, **kwargs: findings.append((args, kwargs)),
             lambda *_: None, lambda *_: None, lambda *_: None,
             allow_active=True)
    assert calls == ["GET", "PUT", "DELETE", "PATCH", "OPTIONS"]
    assert len(findings) == 3
    assert all(kwargs["confidence"] == "suspected" for _, kwargs in findings)
