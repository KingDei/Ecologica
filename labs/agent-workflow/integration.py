"""Synthetic REST system and webhook (actual local HTTP requests)."""
from contextlib import contextmanager
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

@contextmanager
def synthetic_system():
    store = {}
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, body):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path != "/plans":
                return self.reply(404, {"error": "not_found"})
            self.reply(200, {"plans": list(store.values())})

        def do_POST(self):
            if self.path != "/webhook":
                return self.reply(404, {"error": "not_found"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 1024:
                    raise ValueError()
                event = json.loads(self.rfile.read(size))
                if not isinstance(event, dict) or set(event) != {"event_id", "servings"}:
                    raise ValueError()
                eid, servings = event["event_id"], event["servings"]
                if not isinstance(eid, str) or not 1 <= len(eid) <= 64 or type(servings) is not int or not 1 <= servings <= 1000:
                    raise ValueError()
            except (ValueError, TypeError):
                return self.reply(400, {"error": "invalid_event"})
            if eid in store and store[eid] != event:
                return self.reply(409, {"error": "event_conflict"})
            duplicate = eid in store
            store[eid] = event
            self.reply(200 if duplicate else 201, {"duplicate": duplicate})

        def log_message(self, *_):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()

def get_plans(base):
    with urlopen(base + "/plans", timeout=3) as response:
        return json.load(response)["plans"]

def post_plan(base, result, event_id):
    # Only trust this orchestrator's locally generated decision, not user/provider claims.
    if result.get("status") != "recorded":
        return None
    event = {"event_id": event_id, "servings": result["record"]["servings"]}
    request = Request(base + "/webhook", data=json.dumps(event).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=3) as response:
        return json.load(response)
