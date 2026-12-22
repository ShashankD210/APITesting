"""Regression tests for conservative findings and safe-by-default scanning."""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("api_pentest_regressions", ROOT / "src" / "api_pentest.py")
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)


def test_http_200_bola_is_suspected_not_confirmed(monkeypatch):
    api.FINDINGS.clear()
    monkeypatch.setattr(api, "http_request", lambda *args, **kwargs: (200, {}, '{"public":true}', None))
    api.test_bola("https://example.test/api/users/10", "GET", {}, None)
    assert api.FINDINGS
    assert all(item["confidence"] == "suspected" for item in api.FINDINGS)
    assert all(item["severity"] != "critical" for item in api.FINDINGS)


def test_http_200_anonymous_and_jwt_are_not_confirmed(monkeypatch):
    api.FINDINGS.clear()
    monkeypatch.setattr(api, "http_request", lambda *args, **kwargs: (200, {}, '{"message":"ok"}', None))
    api.test_auth("https://example.test/api/users", "GET", {}, None)
    assert api.FINDINGS
    assert all(item["confidence"] == "suspected" for item in api.FINDINGS)
    assert all(item["severity"] != "critical" for item in api.FINDINGS)


def test_active_write_probes_are_disabled_by_default(monkeypatch):
    api.FINDINGS.clear()
    api.ALLOW_ACTIVE_PROBES = False
    calls = []
    monkeypatch.setattr(api, "http_request", lambda *args, **kwargs: calls.append(args) or (200, {}, "{}", None))
    api.test_function_auth("https://example.test/resource/1", "GET", {}, None)
    api.test_mass_assignment("https://example.test/resource/1", "POST", {}, "{}")
    api.test_sqli("https://example.test/resource?id=1", "GET", {}, None)
    assert calls == []


def test_delay_default_is_nonzero():
    args = api.build_parser().parse_args(["--modules-info"])
    assert args.delay == 0.2


def test_rate_limit_burst_skips_write_methods(monkeypatch):
    calls = []
    monkeypatch.setattr(api, "http_request", lambda *args, **kwargs: calls.append(args))
    api.test_rate_limiting("https://example.test/submit", "POST", {}, "{}")
    assert calls == []
