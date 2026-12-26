"""Reproducible checks for synthetic lesson data (not Excel/browser execution)."""
import csv
import json
import re
import unittest
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
with (ROOT / "reciclaje.csv").open(encoding="utf-8", newline="") as f:
    DATA = [(int(r["Semana"]), r["Equipo"], int(r["Papel_kg"]), int(r["Plastico_kg"])) for r in csv.DictReader(f)]
TOTALS = [paper + plastic for _, _, paper, plastic in DATA]

class LessonChecks(unittest.TestCase):
    def test_data_integrity(self):
        self.assertEqual(len(DATA), 6)
        self.assertEqual(len({(w,e) for w,e,_,_ in DATA}), 6)
        self.assertTrue(all(w in (1,2) and e in "ABC" and p >= 0 and q >= 0 for w,e,p,q in DATA))
    def test_row_totals(self):
        self.assertEqual(TOTALS, [20, 25, 17, 25, 27, 23])
    def test_summary(self):
        self.assertEqual(sum(TOTALS), 137)
        self.assertAlmostEqual(sum(TOTALS)/len(TOTALS), 22.8333333333)
        self.assertEqual(sum(x>=25 for x in TOTALS), 3)
    def test_categories(self):
        self.assertEqual(sum(p for _,_,p,_ in DATA), 82)
        self.assertEqual(sum(q for _,_,_,q in DATA), 55)
    def test_teams_and_weeks(self):
        teams, weeks = defaultdict(int), defaultdict(int)
        for w,e,p,q in DATA:
            teams[e]+=p+q
            weeks[w]+=p+q
        self.assertEqual(dict(teams), {"A":45,"B":52,"C":40})
        self.assertEqual(dict(weeks), {1:62,2:75})
    def test_demo_matches_csv(self):
        page=(ROOT / "demo.html").read_text(encoding="utf-8")
        match=re.search(r'<script type="application/json" id="data">(.*?)</script>',page, re.S)
        self.assertIsNotNone(match)
        self.assertEqual(json.loads(match.group(1)), [list(row) for row in DATA])
    def test_answer_key_consistency(self):
        key=(ROOT / "CLAVE-Y-RUBRICA.md").read_text(encoding="utf-8")
        for phrase in ("137 kg", "22,83 kg", "3 registros", "52 kg"):
            self.assertIn(phrase, key)
        self.assertNotIn("145 kg", key)

if __name__ == "__main__":
    unittest.main()
