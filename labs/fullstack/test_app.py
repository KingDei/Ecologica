import tempfile
from pathlib import Path
import unittest
from app import create_app, import_csv

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "test.db"
        self.csv = Path(self.tmp.name) / "test.csv"
        self.client = create_app(self.db).test_client()

    def write(self, data):
        self.csv.write_text("date,servings,waste_g\n" + data)

    def test_empty(self):
        self.assertEqual(self.client.get("/api/summary").json,
                         dict(dias=0, raciones=0, restos_g=0, g_por_racion=None))

    def test_weighted_metric_and_idempotence(self):
        self.write("2026-12-01,10,1000\n2026-12-02,30,0\n")
        import_csv(self.csv, self.db)
        import_csv(self.csv, self.db)
        self.assertEqual(self.client.get("/api/summary").json["g_por_racion"], 25)
        self.assertEqual(len(self.client.get("/api/days").json["days"]), 2)

    def test_reject_invalid_without_partial_write(self):
        self.write("2026-12-01,10,100\n2026-12-02,0,20\n")
        with self.assertRaises(ValueError):
            import_csv(self.csv, self.db)
        self.assertEqual(self.client.get("/api/days").json["days"], [])

    def test_update_existing(self):
        self.write("2026-12-01,10,100\n")
        import_csv(self.csv, self.db)
        self.write("2026-12-01,10,200\n")
        import_csv(self.csv, self.db)
        self.assertEqual(self.client.get("/api/summary").json["g_por_racion"], 20)
