import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tracker import validate, render

BASE = Path(__file__).parent

class TrackerTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((BASE / "project.json").read_text(encoding="utf-8"))

    def test_valid_baseline(self):
        ordered, covered = validate(self.data)
        self.assertEqual([r["id"] for r in ordered], ["REQ-01","REQ-02","REQ-03","REQ-04","REQ-05"])
        self.assertEqual(len(covered), 8)
        self.assertEqual(sum(r["estimate"] for r in ordered if r["priority"] == "Must"), 8)

    def test_missing_mandatory_field(self):
        del self.data["requirements"][0]["problem"]
        with self.assertRaisesRegex(ValueError, "Campo obligatorio"):
            validate(self.data)

    def test_duplicate_requirement(self):
        self.data["requirements"].append(copy.deepcopy(self.data["requirements"][0]))
        with self.assertRaisesRegex(ValueError, "ID duplicado"):
            validate(self.data)

    def test_duplicate_criterion(self):
        self.data["requirements"][1]["criteria"][0]["id"] = "AC-01A"
        with self.assertRaisesRegex(ValueError, "Criterio duplicado"):
            validate(self.data)

    def test_uncovered_criterion(self):
        self.data["tests"].pop()
        with self.assertRaisesRegex(ValueError, "Criterio sin caso"):
            validate(self.data)

    def test_unknown_test_target(self):
        self.data["tests"][0]["criterion"] = "AC-X"
        with self.assertRaisesRegex(ValueError, "Prueba sin criterio"):
            validate(self.data)

    def test_cycle(self):
        self.data["requirements"][0]["dependencies"] = ["REQ-02"]
        with self.assertRaisesRegex(ValueError, "Ciclo"):
            validate(self.data)

    def test_unknown_dependency(self):
        self.data["requirements"][2]["dependencies"] = ["REQ-X"]
        with self.assertRaisesRegex(ValueError, "Dependencia desconocida"):
            validate(self.data)

    def test_must_cannot_depend_on_could(self):
        self.data["requirements"][1]["dependencies"] = ["REQ-05"]
        with self.assertRaisesRegex(ValueError, "fuera de MVP"):
            validate(self.data)

    def test_no_false_acceptance(self):
        self.data["tests"][0]["status"] = "Aprobado"
        with self.assertRaisesRegex(ValueError, "No atribuir ejecución"):
            validate(self.data)

    def test_unknown_change_target(self):
        self.data["changes"][0]["requirements"] = ["REQ-X"]
        with self.assertRaisesRegex(ValueError, "Cambio sin requisito"):
            validate(self.data)

    def test_cli_and_report(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "reporte.md"
            result = subprocess.run([sys.executable,str(BASE/"tracker.py"), str(BASE/"project.json"), "--output", str(dest)],capture_output=True,text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(dest.read_text(encoding="utf-8"),render(self.data))
            self.assertIn("MVP estimado: 8 puntos", dest.read_text(encoding="utf-8"))
            self.assertIn("Pruebas de aplicación ejecutadas: 0", dest.read_text(encoding="utf-8"))
            self.assertIn("| REQ-05 | AC-05A | CP-08 | No ejecutado |", dest.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
