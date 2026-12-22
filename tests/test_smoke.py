#!/usr/bin/env python3
"""
Smoke tests for API PenTest Suite.
Run with: python3 -m pytest tests/ -v
or:       python3 tests/test_smoke.py
"""

import ast
import json
import os
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_PATH = os.path.join(PROJECT_ROOT, "src", "api_pentest.py")


def test_source_file_exists():
    assert os.path.isfile(SRC_PATH), f"Source file missing: {SRC_PATH}"


def test_source_syntax():
    with open(SRC_PATH, "r", encoding="utf-8") as fh:
        source = fh.read()
    ast.parse(source)


def test_shebang():
    with open(SRC_PATH, "r", encoding="utf-8") as fh:
        first_line = fh.readline().strip()
    assert first_line == "#!/usr/bin/env python3", f"Bad shebang: {first_line}"


def test_help_exit_code_zero():
    result = subprocess.run(
        [sys.executable, SRC_PATH, "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Help failed: {result.stderr}"
    assert "API PenTest Suite" in result.stdout


def test_missing_url_exit_code_nonzero():
    result = subprocess.run(
        [sys.executable, SRC_PATH],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_invalid_url_exit_code_nonzero():
    result = subprocess.run(
        [sys.executable, SRC_PATH, "-u", "not-a-url"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0


def test_yes_flag_skips_prompt():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            payload = b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def log_message(self, *_args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = tmp.name
    try:
        result = subprocess.run(
            [
                sys.executable, SRC_PATH, "--no-color",
                "-u", f"http://127.0.0.1:{server.server_port}/health",
                "--modules", "excess", "--yes", "--output", tmp_path,
                "--timeout", "5",
            ],
            capture_output=True, text=True, timeout=20,
        )
        assert result.returncode == 0, f"Run failed: {result.stderr}"
        with open(tmp_path, "r", encoding="utf-8") as fh:
            report = json.load(fh)
        assert "findings" in report
        assert report["target"].startswith("http://127.0.0.1:")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def test_modules_registry():
    with open(SRC_PATH, "r", encoding="utf-8") as fh:
        source = fh.read()
    tree = ast.parse(source)
    mod_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "MODULES":
                    if isinstance(node.value, ast.Dict):
                        for key in node.value.keys:
                            if isinstance(key, ast.Constant) and isinstance(key.value, str):
                                mod_names.add(key.value)
    expected = {
        "bola", "auth", "excess", "ratelimit",
        "funcauth", "massassign", "sqli", "ssrf", "cors", "headers", "inventory",
    }
    assert expected.issubset(mod_names), f"Missing modules: {expected - mod_names}"


if __name__ == "__main__":
    tests = [
        test_source_file_exists,
        test_source_syntax,
        test_shebang,
        test_help_exit_code_zero,
        test_missing_url_exit_code_nonzero,
        test_invalid_url_exit_code_nonzero,
        test_yes_flag_skips_prompt,
        test_modules_registry,
    ]
    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            print(f"  [PASS] {t.__name__}")
            passed += 1
        except AssertionError as exc:
            print(f"  [FAIL] {t.__name__}: {exc}")
            failed += 1
        except Exception as exc:
            print(f"  [ERROR] {t.__name__}: {exc}")
            failed += 1

    print(f"\n  {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
