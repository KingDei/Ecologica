"""Synthetic CRM training prototype. Runs locally, no Salesforce service connection."""
import argparse
import json
import re
import sqlite3
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

STAGES = ("Qualification", "Proposal", "Negotiation", "Closed Won", "Closed Lost")
TRANSITIONS = {
    "Qualification": {"Proposal", "Closed Lost"},
    "Proposal": {"Negotiation", "Closed Lost"},
    "Negotiation": {"Closed Won", "Closed Lost"},
    "Closed Won": set(),
    "Closed Lost": set(),
}
DDL = """
CREATE TABLE IF NOT EXISTS lead(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, company TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE, status TEXT NOT NULL DEFAULT 'New'
    CHECK(status IN ('New','Converted'))
);
CREATE TABLE IF NOT EXISTS account(id INTEGER PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE UNIQUE);
CREATE TABLE IF NOT EXISTS contact(
 id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL REFERENCES account(id),
 name TEXT NOT NULL, email TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS opportunity(
 id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL UNIQUE REFERENCES lead(id),
 account_id INTEGER NOT NULL REFERENCES account(id), contact_id INTEGER NOT NULL REFERENCES contact(id),
 amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
 stage TEXT NOT NULL CHECK(stage IN ('Qualification','Proposal','Negotiation','Closed Won','Closed Lost'))
);
"""


class Problem(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message
        super().__init__(message)


@contextmanager
def database(path):
    conn = sqlite3.connect(path, timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
    finally:
        conn.close()


def initialize(path):
    with sqlite3.connect(path) as conn:
        conn.executescript(DDL)


def clean_text(data, key, limit=100):
    value = data.get(key)
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
        raise Problem(400, f"invalid {key}")
    return " ".join(value.split())


def create_lead(conn, data):
    name, company = (clean_text(data, key) for key in ("name", "company"))
    email = clean_text(data, "email", 254).lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise Problem(400, "invalid email")
    # Only reserved test domain are permitted in this synthetic lab.
    if not email.endswith("@example.test"):
        raise Problem(400, "use fictional @example.test addresses")
    try:
        cur = conn.execute("INSERT INTO lead(name,company,email) VALUES(?,?,?)", (name, company, email))
    except sqlite3.IntegrityError as exc:
        raise Problem(409, "lead email already exists") from exc
    return dict(conn.execute("SELECT * FROM lead WHERE id=?", (cur.lastrowid,)).fetchone())


def convert(conn, lead_id, data):
    cents = data.get("amount_cents")
    if type(cents) is not int or not 0 <= cents <= 100_000_000_00:
        raise Problem(400, "amount_cents must be a non-negative integer within the lab limit")
    # Immediate lock serializes competing conversions; entire operation is atomic.
    conn.execute("BEGIN IMMEDIATE")
    lead = conn.execute("SELECT * FROM lead WHERE id=?", (lead_id,)).fetchone()
    if not lead:
        raise Problem(404, "lead not found")
    existing = conn.execute("SELECT * FROM opportunity WHERE lead_id=?", (lead_id,)).fetchone()
    if existing:
        if existing["amount_cents"] != cents:
            raise Problem(409, "conversion already exists with different amount")
        return dict(existing), False
    conn.execute("INSERT OR IGNORE INTO account(name) VALUES(?)", (lead["company"],))
    account_id = conn.execute("SELECT id FROM account WHERE name=? COLLATE NOCASE", (lead["company"],)).fetchone()[0]
    contact = conn.execute("SELECT * FROM contact WHERE email=?", (lead["email"],)).fetchone()
    if contact and contact["account_id"] != account_id:
        raise Problem(409, "contact is associated to a different account")
    if not contact:
        contact_id = conn.execute("INSERT INTO contact(account_id,name,email) VALUES(?,?,?)",
                                  (account_id, lead["name"], lead["email"])).lastrowid
    else:
        contact_id = contact["id"]
    opportunity_id = conn.execute(
        "INSERT INTO opportunity(lead_id,account_id,contact_id,amount_cents,stage) VALUES(?,?,?,?,?)",
        (lead_id, account_id, contact_id, cents, STAGES[0])).lastrowid
    conn.execute("UPDATE lead SET status='Converted' WHERE id=?", (lead_id,))
    return dict(conn.execute("SELECT * FROM opportunity WHERE id=?", (opportunity_id,)).fetchone()), True


def change_stage(conn, opportunity_id, data):
    stage = data.get("stage")
    if not isinstance(stage, str) or stage not in STAGES:
        raise Problem(400, "invalid stage")
    conn.execute("BEGIN IMMEDIATE")
    row = conn.execute("SELECT * FROM opportunity WHERE id=?", (opportunity_id,)).fetchone()
    if not row:
        raise Problem(404, "opportunity not found")
    if stage != row["stage"] and stage not in TRANSITIONS[row["stage"]]:
        raise Problem(409, "transition not allowed")
    conn.execute("UPDATE opportunity SET stage=? WHERE id=?", (stage, opportunity_id))
    return dict(conn.execute("SELECT * FROM opportunity WHERE id=?", (opportunity_id,)).fetchone())


def overview(conn):
    result = {}
    for table in ("lead", "account", "contact", "opportunity"):
        result["opportunities" if table == "opportunity" else table + "s"] = [dict(r) for r in conn.execute(f"SELECT * FROM {table} ORDER BY id")]
    summary = {s: {"count": 0, "amount_cents": 0} for s in STAGES}
    for r in conn.execute("SELECT stage, COUNT(*) AS n, SUM(amount_cents) AS total FROM opportunity GROUP BY stage"):
        summary[r["stage"]] = {"count": r["n"], "amount_cents": r["total"]}
    result["pipeline"] = summary
    result["open_pipeline_cents"] = sum(summary[s]["amount_cents"] for s in STAGES[:3])
    result["won_cents"] = summary["Closed Won"]["amount_cents"]
    return result


def server(path, port=8771):
    initialize(path)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, payload, mime="application/json"):
            raw = json.dumps(payload).encode() if mime == "application/json" else payload
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def dispatch(self):
            try:
                if self.command == "GET" and self.path == "/":
                    return self.reply(200, Path(__file__).with_name("index.html").read_bytes(), "text/html; charset=utf-8")
                if self.command == "GET" and self.path == "/health":
                    return self.reply(200, {"status": "ok"})
                if self.command == "GET" and self.path == "/api/overview":
                    with database(path) as conn:
                        response = overview(conn)
                    return self.reply(200, response)
                if self.command not in ("POST", "PATCH"):
                    raise Problem(404, "not found")
                try:
                    n = int(self.headers.get("Content-Length", "0"))
                    if not 1 <= n <= 10_000:
                        raise ValueError()
                    data = json.loads(self.rfile.read(n))
                    if not isinstance(data, dict):
                        raise ValueError()
                except (ValueError, UnicodeError) as exc:
                    raise Problem(400, "invalid JSON body") from exc
                with database(path) as conn:
                    # explicit commit before closing connection; rollback on error
                    try:
                        if self.command == "POST" and self.path == "/api/leads":
                            response, status = create_lead(conn, data), 201
                        elif self.command == "POST" and (m := re.fullmatch(r"/api/leads/(\d+)/convert", self.path)):
                            response, created = convert(conn, int(m[1]), data)
                            status = 201 if created else 200
                        elif self.command == "PATCH" and (m := re.fullmatch(r"/api/opportunities/(\d+)", self.path)):
                            response, status = change_stage(conn, int(m[1]), data), 200
                        else:
                            raise Problem(404, "not found")
                        conn.commit()
                    except Exception:
                        conn.rollback()
                        raise
                return self.reply(status, response)
            except Problem as exc:
                return self.reply(exc.status, {"error": exc.message})

        do_GET = do_POST = do_PATCH = dispatch

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="crm.sqlite3")
    parser.add_argument("--port", type=int, default=8771)
    options = parser.parse_args()
    with server(options.db, options.port) as httpd:
        print(f"CRM lab http://127.0.0.1:{httpd.server_port}", flush=True)
        httpd.serve_forever()
