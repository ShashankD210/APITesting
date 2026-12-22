"""Disposable in-process API fixture with tenant/user identities and reset support."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class ControlledAPI:
    def __init__(self):
        self.reset()
        fixture = self

        class Handler(BaseHTTPRequestHandler):
            def _send(self, status, payload):
                body = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _identity(self):
                return self.headers.get("Authorization", "").replace("Bearer ", "")

            def do_GET(self):
                user = fixture.identities.get(self._identity())
                if self.path.startswith("/objects/"):
                    obj_id = self.path.rsplit("/", 1)[-1]
                    obj = fixture.objects.get(obj_id)
                    if not user or not obj:
                        return self._send(404 if not obj else 401, {"error": "not found"})
                    if obj["tenant"] != user["tenant"] or (obj["owner_id"] != user["id"] and user["role"] != "admin"):
                        return self._send(403, {"error": "forbidden"})
                    return self._send(200, obj)
                if self.path == "/admin":
                    if not user or user["role"] != "admin":
                        return self._send(403, {"error": "forbidden"})
                    return self._send(200, {"admin": True})
                if self.path == "/profile":
                    if not user:
                        return self._send(401, {"error": "unauthorized"})
                    return self._send(200, {"user": user["id"], "tenant": user["tenant"]})
                if self.path == "/limited":
                    fixture.rate_hits += 1
                    if fixture.rate_hits > 5:
                        return self._send(429, {"error": "rate limited"})
                    return self._send(200, {"ok": True})
                if self.path == "/upstream":
                    return self._send(200, {"id": "partner-1", "status": "ok", "isAdmin": True})
                return self._send(404, {"error": "not found"})

            def do_POST(self):
                user = fixture.identities.get(self._identity())
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length) or b"{}")
                if self.path == "/transfer":
                    key = self.headers.get("Idempotency-Key")
                    if not key:
                        return self._send(400, {"error": "idempotency key required"})
                    if key in fixture.transfers:
                        return self._send(200, fixture.transfers[key])
                    result = {"transfer_id": "tx-1", "amount": payload.get("amount", 0)}
                    fixture.transfers[key] = result
                    return self._send(201, result)
                if self.path == "/profile":
                    if not user:
                        return self._send(401, {"error": "unauthorized"})
                    # role changes are intentionally ignored by the fixture
                    return self._send(200, {"user": user["id"], "role": user["role"]})
                return self._send(404, {"error": "not found"})

            def log_message(self, *_args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:%d" % self.server.server_port

    def reset(self):
        self.identities = {
            "alice-token": {"id": "alice", "tenant": "tenant-a", "role": "user"},
            "bob-token": {"id": "bob", "tenant": "tenant-b", "role": "user"},
            "admin-token": {"id": "admin", "tenant": "tenant-a", "role": "admin"},
        }
        self.objects = {
            "object-a": {"id": "object-a", "tenant": "tenant-a", "owner_id": "alice", "value": "alpha"},
            "object-b": {"id": "object-b", "tenant": "tenant-b", "owner_id": "bob", "value": "beta"},
            "object-admin": {"id": "object-admin", "tenant": "tenant-a", "owner_id": "admin", "value": "admin-only"},
        }
        self.transfers = {}
        self.rate_hits = 0

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
