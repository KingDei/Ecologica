import json
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from deploy import active, deploy, probe

class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)

    def events(self):
        return [json.loads(x) for x in (self.path / "events.jsonl").read_text().splitlines()]

    def test_good_health_and_agent_probe(self):
        self.assertEqual(probe("good"), (True, 200))

    def test_broken_health(self):
        self.assertEqual(probe("broken"), (False, 503))

    def test_promote(self):
        self.assertTrue(deploy(self.path, "good"))
        self.assertEqual(active(self.path), "good")
        self.assertEqual(self.events()[-1]["event"], "promoted")

    def test_rollback_keeps_active(self):
        deploy(self.path, "good")
        self.assertFalse(deploy(self.path, "broken"))
        self.assertEqual(active(self.path), "good")
        self.assertEqual(self.events()[-2]["event"], "probe_failed")
        self.assertEqual(self.events()[-2]["probe"], 503)
        self.assertEqual(self.events()[-1]["event"], "rollback_verified")
        self.assertEqual(probe(active(self.path)), (True, 200))

    def test_no_prior_release(self):
        self.assertFalse(deploy(self.path, "broken"))
        self.assertIsNone(active(self.path))
        self.assertEqual(self.events()[-1]["event"], "rollback_unavailable")

    def test_cli_real_exit_status(self):
        def run(*args):
            return subprocess.run([sys.executable, "deploy.py", "--state", str(self.path), *args],
                                  capture_output=True, text=True)
        self.assertEqual(run("deploy", "good").returncode, 0)
        failure = run("deploy", "broken")
        self.assertEqual(failure.returncode, 2)
        self.assertEqual(json.loads(run("status").stdout), {"active":"good"})
        self.assertIn("rollback_verified", run("logs").stdout)
