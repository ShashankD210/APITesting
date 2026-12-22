"""Local integration tests against a controlled HTTP API fixture."""
import importlib.util
import pathlib
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("api_pentest", ROOT / "src" / "api_pentest.py")
api = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(api)


def test_scanner_integrates_with_local_api_and_blocks_cross_origin_redirects():
    external_hits = []

    class ExternalHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            external_hits.append(self.path)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"external")

        def log_message(self, *_args):
            pass

    external = ThreadingHTTPServer(("127.0.0.1", 0), ExternalHandler)
    external_thread = threading.Thread(target=external.serve_forever, daemon=True)
    external_thread.start()

    class ApiHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/redirect":
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{external.server_port}/outside-scope")
                self.end_headers()
                return
            payload = b'{"status":"ok","service":"fixture"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *_args):
            pass

    api_server = ThreadingHTTPServer(("127.0.0.1", 0), ApiHandler)
    api_thread = threading.Thread(target=api_server.serve_forever, daemon=True)
    api_thread.start()
    try:
        origin = ("http", "127.0.0.1", api_server.server_port)
        api.SCAN_SCOPE_ORIGIN = origin
        api.SCAN_REQUEST_COUNT = 0
        api.SCAN_REQUEST_BUDGET = 5

        status, _headers, body, _waf = api.http_request(
            f"http://127.0.0.1:{api_server.server_port}/health", retries=1
        )
        assert status == 200
        assert '"status":"ok"' in body

        redirect_status, _headers, _body, _waf = api.http_request(
            f"http://127.0.0.1:{api_server.server_port}/redirect", retries=1
        )
        assert redirect_status == 302
        assert external_hits == []
        assert api.SCAN_REQUEST_COUNT == 2
    finally:
        api.SCAN_SCOPE_ORIGIN = None
        api.SCAN_REQUEST_BUDGET = 100
        api_server.shutdown()
        api_server.server_close()
        api_thread.join(timeout=2)
        external.shutdown()
        external.server_close()
        external_thread.join(timeout=2)
