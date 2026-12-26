"""Synthetic regional case management; local demo, no external services."""
import argparse
import json
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).parent
POLICY = {
    "CO": {"name": "Colombia", "queue": "LATAM", "language": "es", "required": ["reference", "summary"]},
    "BR": {"name": "Brazil", "queue": "BRAZIL", "language": "pt", "required": ["reference", "summary", "client_code"]},
    "IN": {"name": "India", "queue": "INDIA", "language": "en", "required": ["reference", "summary", "client_code"]},
}
TRANSITIONS = {"new": {"in_review"}, "in_review": {"resolved"}, "resolved": {"in_review"}}
class Problem(Exception):
    def __init__(self, code, message):
        self.code, self.message = code, message

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

@contextmanager
def connect(db):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute('PRAGMA foreign_keys=ON')
        with conn:
            yield conn
    finally:
        conn.close()

def initialize(db):
    with connect(db) as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS cases (
          id INTEGER PRIMARY KEY, region TEXT NOT NULL, reference TEXT NOT NULL,
          summary TEXT NOT NULL, client_code TEXT NOT NULL,
          queue TEXT NOT NULL, language TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'new', created_at TEXT NOT NULL,
          UNIQUE(region,reference)
        );
        CREATE TABLE IF NOT EXISTS history (
          id INTEGER PRIMARY KEY, case_id INTEGER NOT NULL REFERENCES cases(id),
          action TEXT NOT NULL, detail TEXT NOT NULL, at TEXT NOT NULL
        );
        """)

def clean(value, name, limit, required=True):
    if value is None and not required:
        return ""
    if not isinstance(value, str):
        raise Problem(400, f"{name} must be a string")
    value = value.strip()
    if (required and not value) or len(value) > limit:
        raise Problem(400, f"{name} must have {'1' if required else '0'}–{limit} characters")
    return value

def audit(conn, case_id, action, detail):
    conn.execute("INSERT INTO history(case_id,action,detail,at) VALUES(?,?,?,?)",
                 (case_id,action,detail,now()))

def create(db, payload):
    region = clean(payload.get("region"), "region", 2).upper()
    policy = POLICY.get(region)
    if policy is None:
        raise Problem(400, "Unknown region")
    reference = clean(payload.get("reference"), "reference", 60).upper()
    summary = clean(payload.get("summary"), "summary", 200)
    client = clean(payload.get("client_code"), "client_code", 60, "client_code" in policy["required"])
    with connect(db) as conn:
        try:
            cur = conn.execute("""
            INSERT INTO cases(region,reference,summary,client_code,queue,language,created_at)
            VALUES(?,?,?,?,?,?,?)""",
                (region,reference,summary,client,policy["queue"],policy["language"],now()))
        except sqlite3.IntegrityError:
            raise Problem(409, "Case reference already exists in this region")
        audit(conn,cur.lastrowid,"created",f"Routed to {policy['queue']}; status new")
        return dict(conn.execute("SELECT * FROM cases WHERE id=?",(cur.lastrowid,)).fetchone())

def list_cases(db, params):
    region = params.get("region",[""])[0].upper()
    status = params.get("status",[""])[0]
    if region and region not in POLICY:
        raise Problem(400,"Unknown region")
    if status and status not in TRANSITIONS:
        raise Problem(400,"Invalid status")
    with connect(db) as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM cases WHERE (?='' OR region=?) AND (?='' OR status=?) ORDER BY id DESC",
            (region,region,status,status))]

def detail(db, case_id):
    with connect(db) as conn:
        row = conn.execute("SELECT * FROM cases WHERE id=?",(case_id,)).fetchone()
        if row is None:
            raise Problem(404,"Case not found")
        result = dict(row)
        result["history"] = [dict(h) for h in conn.execute(
            "SELECT action,detail,at FROM history WHERE case_id=? ORDER BY id",(case_id,))]
        return result

def transition(db, case_id, payload):
    target = clean(payload.get("status"), "status", 20)
    if target not in TRANSITIONS:
        raise Problem(400,"Invalid status")
    note = clean(payload.get("note"), "note", 200, required=True)
    with connect(db) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT status FROM cases WHERE id=?",(case_id,)).fetchone()
        if row is None:
            raise Problem(404,"Case not found")
        old = row["status"]
        if target not in TRANSITIONS[old]:
            raise Problem(409,f"Cannot move from {old} to {target}")
        conn.execute("UPDATE cases SET status=? WHERE id=?",(target,case_id))
        audit(conn,case_id,"status_changed",f"{old} -> {target}: {note}")
        return dict(conn.execute("SELECT * FROM cases WHERE id=?",(case_id,)).fetchone())

def make_server(db, host="127.0.0.1", port=8766):
    initialize(db)
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, value, mime="application/json"):
            raw = json.dumps(value,ensure_ascii=False).encode("utf-8") if mime=="application/json" else value
            self.send_response(code)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(raw)))
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(raw)

        def body(self):
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0 < size <= 16384:
                    raise Problem(400,"Request body must contain 1–16384 bytes")
                data = json.loads(self.rfile.read(size))
                if not isinstance(data,dict):
                    raise Problem(400,"Expected a JSON object")
                return data
            except (ValueError,UnicodeDecodeError):
                raise Problem(400,"Invalid JSON")

        def dispatch(self, method):
            parts = urlsplit(self.path)
            path = parts.path
            try:
                if method=="GET" and path=="/":
                    return self.reply(200,(ROOT/"index.html").read_bytes(),"text/html")
                if method=="GET" and path=="/health":
                    return self.reply(200,{"status":"ok"})
                if method=="GET" and path=="/api/policies":
                    return self.reply(200,POLICY)
                if path=="/api/cases":
                    if method=="POST":
                        return self.reply(201,create(db,self.body()))
                    if method=="GET":
                        return self.reply(200,list_cases(db,parse_qs(parts.query)))
                prefix="/api/cases/"
                if path.startswith(prefix) and path[len(prefix):].isdigit():
                    case_id=int(path[len(prefix):])
                    if method=="GET":
                        return self.reply(200,detail(db,case_id))
                    if method=="PATCH":
                        return self.reply(200,transition(db,case_id,self.body()))
                raise Problem(404,"Route not found")
            except Problem as exc:
                self.reply(exc.code,{"error":exc.message})
        def do_GET(self): self.dispatch("GET")
        def do_POST(self): self.dispatch("POST")
        def do_PATCH(self): self.dispatch("PATCH")
        def log_message(self,*args): pass
    return ThreadingHTTPServer((host,port),Handler)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db",default="demo.sqlite3")
    parser.add_argument("--port",type=int,default=8766)
    args=parser.parse_args()
    server=make_server(args.db,port=args.port)
    print(f"Local demo: http://127.0.0.1:{server.server_port}",flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
