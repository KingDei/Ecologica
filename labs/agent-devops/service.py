"""Ephemeral fictional agent HTTP service."""
import argparse
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

RELEASES = {"good": True, "broken": False}

def make_server(release, port=0):
    if release not in RELEASES:
        raise ValueError("Unknown release")
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, payload):
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path != "/health":
                return self.reply(404, {"error":"not_found"})
            self.reply(200 if RELEASES[release] else 503, {"release":release, "healthy":RELEASES[release]})

        def do_POST(self):
            if self.path != "/agent":
                return self.reply(404, {"error":"not_found"})
            if not RELEASES[release]:
                return self.reply(503, {"error":"unavailable"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 512:
                    raise ValueError()
                payload = json.loads(self.rfile.read(size))
                if payload != {"query":"status"}:
                    raise ValueError()
            except (ValueError, TypeError):
                return self.reply(400, {"error":"invalid_request"})
            return self.reply(200, {"answer":"Synthetic agent available", "release":release})

        def log_message(self, *_):
            pass
    return HTTPServer(("127.0.0.1", port), Handler)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--state", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    release = json.loads((args.state / "active.json").read_text())["active"]
    with make_server(release, args.port) as server:
        server.serve_forever()
