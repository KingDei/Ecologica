"""Synthetic helpdesk application for a QA portfolio lab; local only."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import urlsplit

class Server(ThreadingHTTPServer):
    def __init__(self, address, simulate_defect=False):
        super().__init__(address, Handler)
        self.tickets = []
        self.lock = Lock()
        self.simulate_defect = simulate_defect

class Handler(BaseHTTPRequestHandler):
    def respond(self, status, value):
        payload = json.dumps(value, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            page = Path(__file__).with_name("index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        elif path == "/api/tickets":
            with self.server.lock:
                self.respond(200, self.server.tickets)
        else:
            self.respond(404, {"error": "Ruta no encontrada"})

    def do_POST(self):
        path = urlsplit(self.path).path
        if path != "/api/tickets":
            return self.respond(404, {"error": "Ruta no encontrada"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                return self.respond(400, {"error": "Tamaño inválido"})
            data = json.loads(self.rfile.read(size))
        except (ValueError, UnicodeDecodeError):
            return self.respond(400, {"error": "JSON inválido"})
        subject = data.get("subject") if isinstance(data, dict) else None
        priority = data.get("priority") if isinstance(data, dict) else None
        if not isinstance(subject, str) or not 3 <= len(subject.strip()) <= 80:
            return self.respond(400, {"error": "Asunto: entre 3 y 80 caracteres"})
        if priority not in ("baja", "media", "alta"):
            return self.respond(400, {"error": "Prioridad inválida"})
        subject = subject.strip()
        with self.server.lock:
            duplicate = any(t["subject"].casefold() == subject.casefold()
                            and t["status"] == "abierto" for t in self.server.tickets)
            if duplicate and not self.server.simulate_defect:
                return self.respond(409, {"error": "Ya existe un ticket abierto"})
            ticket = {"id": len(self.server.tickets) + 1, "subject": subject,
                      "priority": priority, "status": "abierto"}
            self.server.tickets.append(ticket)
            return self.respond(201, ticket)

    def do_PATCH(self):
        path = urlsplit(self.path).path.split("/")
        if len(path) != 5 or path[:3] != ["", "api", "tickets"] or path[4] != "close":
            return self.respond(404, {"error": "Ruta no encontrada"})
        with self.server.lock:
            ticket = next((t for t in self.server.tickets if str(t["id"]) == path[3]), None)
            if ticket is None:
                return self.respond(404, {"error": "Ticket no encontrado"})
            if ticket["status"] == "cerrado":
                return self.respond(409, {"error": "Ya está cerrado"})
            ticket["status"] = "cerrado"
            return self.respond(200, ticket)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--simulate-defect", action="store_true",
                        help="Teaching fixture: intentionally allow open duplicates.")
    args = parser.parse_args()
    server = Server(("127.0.0.1", args.port), args.simulate_defect)
    print(f"QA lab: http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
