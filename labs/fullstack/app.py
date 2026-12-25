import argparse
import csv
from datetime import date
from pathlib import Path
import sqlite3
from flask import Flask, jsonify

def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS days (
        date TEXT PRIMARY KEY, servings INTEGER NOT NULL CHECK(servings > 0),
        waste_g INTEGER NOT NULL CHECK(waste_g >= 0))""")
    return db

def import_csv(path, db_path):
    rows = []
    with open(path, newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["date", "servings", "waste_g"]:
            raise ValueError("Invalid CSV header")
        seen = set()
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("Invalid CSV column count")
            day = date.fromisoformat(row["date"]).isoformat()
            servings = int(row["servings"])
            waste = int(row["waste_g"])
            if day in seen or not 0 < servings <= 1_000_000 or not 0 <= waste <= 1_000_000_000:
                raise ValueError("Invalid or duplicate day")
            seen.add(day)
            rows.append((day, servings, waste))
    db = connect(db_path)
    try:
        with db:
            db.executemany("""INSERT INTO days VALUES (?, ?, ?)
                ON CONFLICT(date) DO UPDATE SET servings=excluded.servings,
                waste_g=excluded.waste_g""", rows)
    finally:
        db.close()
    return len(rows)

def create_app(db_path):
    app = Flask(__name__)
    @app.get("/api/days")
    def days():
        db = connect(db_path)
        try:
            return jsonify(days=[dict(row) for row in db.execute("SELECT * FROM days ORDER BY date")])
        finally:
            db.close()

    @app.get("/api/summary")
    def summary():
        db = connect(db_path)
        try:
            row = db.execute("""SELECT COUNT(*) AS dias, COALESCE(SUM(servings), 0) AS raciones,
                COALESCE(SUM(waste_g), 0) AS restos_g FROM days""").fetchone()
            result = dict(row)
            result["g_por_racion"] = round(result["restos_g"] / result["raciones"], 2) if result["raciones"] else None
            return jsonify(result)
        finally:
            db.close()
    return app

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=str(Path(__file__).with_name("ecologica.db")))
    sub = parser.add_subparsers(dest="cmd", required=True)
    imp = sub.add_parser("import")
    imp.add_argument("csv")
    sub.add_parser("serve")
    args = parser.parse_args()
    if args.cmd == "import":
        print(f"Loaded {import_csv(args.csv, args.db)} days")
    else:
        create_app(args.db).run(host="127.0.0.1", port=5000)
