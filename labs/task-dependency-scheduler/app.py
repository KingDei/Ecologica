"""Local HTTP API and browser entry point, using only the standard library."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from scheduler import ValidationError, validated_schedule, schedule
from storage import TaskStore


def handler_for(store):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, data, content_type="application/json; charset=utf-8"):
            body = data if isinstance(data, bytes) else json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                return self.reply(200, Path(__file__).with_name("index.html").read_bytes(),
                                  "text/html; charset=utf-8")
            if self.path == "/health":
                return self.reply(200, {"status": "ok"})
            if self.path == "/api/tasks":
                return self.reply(200, [t.as_dict() for t in store.get()])
            if self.path == "/api/schedule":
                return self.reply(200, [t.as_dict() for t in schedule(store.get())])
            return self.reply(404, {"error": "Not found"})

        def do_POST(self):
            if self.path != "/api/tasks":
                return self.reply(404, {"error": "Not found"})
            if self.headers.get_content_type() != "application/json":
                return self.reply(415, {"error": "Use application/json"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 100_000:
                    raise ValidationError("Request must be between 1 and 100000 bytes")
                tasks, ordered = validated_schedule(json.loads(self.rfile.read(length)))
                store.replace(tasks)
            except (ValidationError, ValueError, UnicodeError) as error:
                return self.reply(400, {"error": str(error)})
            return self.reply(200, {"tasks": len(tasks), "schedule": [t.as_dict() for t in ordered]})

    return Handler


def build_server(path, port=8768):
    return ThreadingHTTPServer(("127.0.0.1", port), handler_for(TaskStore(path)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="tasks.sqlite3")
    parser.add_argument("--port", default=8768, type=int)
    args = parser.parse_args()
    with build_server(args.db, args.port) as server:
        print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
