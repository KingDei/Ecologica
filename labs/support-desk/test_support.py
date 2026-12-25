import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from support import connect, create, advance, history, list_tickets, report, seed

class DeskTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def test_seed_is_idempotent(self):
        self.assertEqual(seed(self.db), {"created": 2})
        self.assertEqual(seed(self.db), {"created": 0})
        self.assertEqual(len(list_tickets(self.db)), 2)

    def test_priority_order(self):
        low = create(self.db, "low", "low")
        high = create(self.db, "high", "high")
        self.assertEqual([item["id"] for item in list_tickets(self.db)], [high, low])

    def test_invalid_transition_does_not_mutate(self):
        ticket = create(self.db, "test", "high")
        with self.assertRaises(ValueError):
            advance(self.db, ticket, "resolved")
        self.assertEqual(list_tickets(self.db)[0]["status"], "open")
        self.assertEqual(len(history(self.db, ticket)), 1)

    def test_transition_and_history(self):
        ticket = create(self.db, "test", "high")
        advance(self.db, ticket, "in_progress")
        advance(self.db, ticket, "resolved")
        self.assertEqual([x["new_status"] for x in history(self.db, ticket)], ["open", "in_progress", "resolved"])
        self.assertEqual(report(self.db)["by_status"]["resolved"], 1)

    def test_bad_title(self):
        with self.assertRaises(ValueError):
            create(self.db, " ", "high")
        self.assertEqual(report(self.db)["total"], 0)

    def test_sql_parameters(self):
        title = "'; DROP TABLE tickets; --"
        create(self.db, title, "high")
        self.assertEqual(list_tickets(self.db)[0]["title"], title)

    def test_missing_ticket(self):
        with self.assertRaises(ValueError):
            advance(self.db, 42, "in_progress")

    def test_cli_persistence_and_rejection(self):
        with tempfile.TemporaryDirectory() as temp:
            db = str(Path(temp) / "demo.db")
            def run(*args):
                return subprocess.run([sys.executable, "support.py", "--db", db, *args], capture_output=True, text=True)
            self.assertEqual(run("seed").returncode, 0)
            err = run("advance", "1", "resolved")
            self.assertEqual(err.returncode, 2)
            self.assertIn("Invalid transition", err.stderr)
            self.assertEqual(run("advance", "1", "in_progress").returncode, 0)
            self.assertEqual(run("advance", "1", "resolved").returncode, 0)
            result = run("report")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["by_status"]["resolved"], 1)
