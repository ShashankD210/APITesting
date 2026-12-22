"""Regression tests for security-critical scanner behaviour."""
import importlib.util
import pathlib
import ssl
import json

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "api_pentest.py"
SPEC = importlib.util.spec_from_file_location("api_pentest", SOURCE)
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)


def test_http_client_keeps_certificate_verification_enabled(monkeypatch):
    captured = {}

    class Response:
        status = 200
        headers = {}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return b"ok"

    class FakeOpener:
        def open(self, _request, timeout):
            captured["timeout"] = timeout
            return Response()

    def fake_build_opener(*handlers):
        captured["context"] = handlers[0]._context
        return FakeOpener()

    monkeypatch.setattr(api.urllib.request, "build_opener", fake_build_opener)
    status, _headers, body, _waf = api.http_request(
        "https://example.test/health", retries=1
    )
    assert status == 200
    assert body == "ok"
    assert captured["context"].check_hostname is True
    assert captured["context"].verify_mode == ssl.CERT_REQUIRED


def test_bola_ignores_empty_query_values(monkeypatch):
    monkeypatch.setattr(api, "http_request", lambda *_args, **_kwargs: (404, {}, "", None))
    api.test_bola("https://example.test/items?id=", "GET", {}, None)


def test_jwt_none_probe_does_not_raise_name_error(monkeypatch, capsys):
    monkeypatch.setattr(api, "http_request", lambda *_args, **_kwargs: (401, {}, "", None))
    api.test_auth(
        "https://example.test/private",
        "GET",
        {"Authorization": "Bearer eyJhbGciOiJub25lIn0.eyJzdWIiOiIxIn0.signature"},
        None,
    )
    assert "JWT alg:none rejected" in capsys.readouterr().out



def test_http_client_blocks_out_of_scope_origin(monkeypatch):
    called = []
    monkeypatch.setattr(api.urllib.request, "build_opener", lambda *_args: called.append(True))
    api.SCAN_SCOPE_ORIGIN = ("https", "allowed.example", 443)
    status, _headers, body, _waf = api.http_request("https://other.example/private", retries=1)
    assert status == 0
    assert body == "out-of-scope origin blocked"
    assert called == []


def test_http_client_enforces_hard_request_budget(monkeypatch):
    class Response:
        status = 200
        headers = {}

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return b"ok"

    class FakeOpener:
        def open(self, _request, timeout):
            return Response()

    monkeypatch.setattr(api.urllib.request, "build_opener", lambda *_args: FakeOpener())
    api.SCAN_SCOPE_ORIGIN = ("https", "example.test", 443)
    api.SCAN_REQUEST_COUNT = 0
    api.SCAN_REQUEST_BUDGET = 1
    first = api.http_request("https://example.test/one", retries=1)
    second = api.http_request("https://example.test/two", retries=1)
    assert first[0] == 200
    assert second[0] == 0
    assert second[2] == "request budget exhausted"
    assert api.SCAN_REQUEST_COUNT == 1
    api.SCAN_SCOPE_ORIGIN = None
    api.SCAN_REQUEST_BUDGET = 100


def test_findings_default_to_suspected_not_confirmed():
    api.FINDINGS.clear()
    api.log_finding("high", "Status-only probe", "HTTP 200 response", "status=200")
    assert api.FINDINGS[-1]["confidence"] == "suspected"
    assert api.FINDINGS[-1]["confidence"] != "confirmed"


def test_ssrf_probe_requires_controlled_https_canary(monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(api, "http_request", lambda *_args, **_kwargs: calls.append(True))
    api.SSRF_CALLBACK_URL = None
    api.test_ssrf("https://example.test/fetch?url=https%3A%2F%2Fexample.org", "GET", {}, None)
    assert calls == []
    assert "controlled HTTPS canary" in capsys.readouterr().out



def test_api9_inventory_flags_route_missing_from_openapi(tmp_path, capsys):
    spec_path = tmp_path / "openapi.json"
    spec_path.write_text(
        json.dumps({"openapi": "3.0.3", "info": {"title": "fixture", "version": "1"}, "paths": {"/known": {"get": {}}}}),
        encoding="utf-8",
    )
    api.OPENAPI_SPEC_PATH = str(spec_path)
    api.FINDINGS.clear()
    api.test_inventory("https://example.test/undocumented", "GET", {}, None)
    assert any("absent from supplied API inventory" in item["title"] for item in api.FINDINGS)
    assert api.FINDINGS[-1]["confidence"] == "suspected"
    api.OPENAPI_SPEC_PATH = None


def test_api9_inventory_matches_openapi_path_parameters(tmp_path, capsys):
    spec_path = tmp_path / "openapi.json"
    spec_path.write_text(
        json.dumps({"openapi": "3.0.3", "info": {"title": "fixture", "version": "1"}, "paths": {"/users/{id}": {"get": {}}}}),
        encoding="utf-8",
    )
    api.OPENAPI_SPEC_PATH = str(spec_path)
    api.FINDINGS.clear()
    api.test_inventory("https://example.test/users/123", "GET", {}, None)
    assert not api.FINDINGS
    assert "represented in the supplied OpenAPI inventory" in capsys.readouterr().out
    api.OPENAPI_SPEC_PATH = None
