
"""Local-only HTTP server on 127.0.0.1:17420 (stdlib http.server)."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .core import DEMO, analyze
from .web import pagina_html

def make_server(port=17420):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def _json(self, code, body):
            data = json.dumps(body).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data))); self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            if self.path == "/":
                data = pagina_html().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data))); self.end_headers()
                self.wfile.write(data)
            elif self.path == "/api/health":
                self._json(200, {"ok": True, "agente": "ara1742", "porta": 17420})
            elif self.path == "/api/demo":
                self._json(200, analyze(DEMO))
            else:
                self._json(404, {"error": "not found"})
        def do_POST(self):
            if self.path != "/api/log":
                return self._json(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                self._json(200, analyze(body))
            except Exception as exc:
                self._json(400, {"error": str(exc)})
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)

def serve():
    print("ARA 1742 Climbing Route Log at http://127.0.0.1:17420")
    make_server().serve_forever()
