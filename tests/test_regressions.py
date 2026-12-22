"""Regression tests for security-critical scanner behaviour."""
import importlib.util
import pathlib
import ssl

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

    def fake_urlopen(_request, timeout, context):
        captured["context"] = context
        captured["timeout"] = timeout
        return Response()

    monkeypatch.setattr(api.urllib.request, "urlopen", fake_urlopen)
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
