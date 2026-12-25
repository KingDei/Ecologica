"""Synthetic support desk command-line application."""
import argparse
import json
import sqlite3
from contextlib import closing
import sys

PRIORITY = {"high": 0, "medium": 1, "low": 2}
TRANSITIONS = {"open": {"in_progress"}, "in_progress": {"resolved", "open"}, "resolved": set()}

def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
      CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY, title TEXT NOT NULL, priority TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'open');
      CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY, ticket INTEGER REFERENCES tickets(id),
        old_status TEXT, new_status TEXT NOT NULL,
        created TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    return db

def create(db, title, priority):
    title = title.strip()
    if not 1 <= len(title) <= 120 or priority not in PRIORITY:
        raise ValueError("Title must be 1-120 characters; priority must be high, medium or low")
    with db:
        row = db.execute("INSERT INTO tickets(title,priority) VALUES (?,?)", (title, priority))
        ticket = row.lastrowid
        db.execute("INSERT INTO events(ticket,new_status) VALUES (?,?)", (ticket, "open"))
    return ticket

def advance(db, ticket, target):
    with db:
        row = db.execute("SELECT status FROM tickets WHERE id=?", (ticket,)).fetchone()
        if row is None:
            raise ValueError("Ticket does not exist")
        current = row["status"]
        if target not in TRANSITIONS[current]:
            raise ValueError(f"Invalid transition: {current} -> {target}")
        changed = db.execute("UPDATE tickets SET status=? WHERE id=? AND status=?", (target, ticket, current))
        if changed.rowcount != 1:
            raise ValueError("Ticket changed; reload and retry")
        db.execute("INSERT INTO events(ticket,old_status,new_status) VALUES (?,?,?)", (ticket, current, target))

def list_tickets(db):
    rows = [dict(row) for row in db.execute("SELECT * FROM tickets")]
    return sorted(rows, key=lambda row: (row["status"] == "resolved", PRIORITY[row["priority"]], row["id"]))

def history(db, ticket):
    if db.execute("SELECT 1 FROM tickets WHERE id=?", (ticket,)).fetchone() is None:
        raise ValueError("Ticket does not exist")
    return [dict(row) for row in db.execute("SELECT * FROM events WHERE ticket=? ORDER BY id", (ticket,))]

def report(db):
    counts = {status: 0 for status in TRANSITIONS}
    counts.update({row[0]: row[1] for row in db.execute("SELECT status,COUNT(*) FROM tickets GROUP BY status")})
    return {"total": sum(counts.values()), "by_status": counts}

def seed(db):
    if list_tickets(db):
        return {"created": 0}
    create(db, "Synthetic: CSV import fails", "high")
    create(db, "Synthetic: Dashboard labels unclear", "low")
    return {"created": 2}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("seed")
    sub.add_parser("list")
    sub.add_parser("report")
    op = sub.add_parser("open")
    op.add_argument("title")
    op.add_argument("priority", choices=PRIORITY)
    move = sub.add_parser("advance")
    move.add_argument("id", type=int)
    move.add_argument("target", choices=TRANSITIONS)
    hist = sub.add_parser("history")
    hist.add_argument("id", type=int)
    args = parser.parse_args()
    try:
        with closing(connect(args.db)) as db:
            if args.cmd == "seed":
                result = seed(db)
            elif args.cmd == "list":
                result = list_tickets(db)
            elif args.cmd == "report":
                result = report(db)
            elif args.cmd == "open":
                result = {"id": create(db, args.title, args.priority)}
            elif args.cmd == "advance":
                advance(db, args.id, args.target)
                result = {"id": args.id, "status": args.target}
            else:
                result = history(db, args.id)
            print(json.dumps(result, indent=2))
        return 0
    except (ValueError, sqlite3.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
