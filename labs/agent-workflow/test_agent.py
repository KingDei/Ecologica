import json
import subprocess
import sys
import unittest
from agent import Approval, Call, Orchestrator, search

class BehaviorTests(unittest.TestCase):
    def test_retrieve_source(self):
        self.assertEqual(search("política de residuos")[0]["source"], "P-001")
    def test_unknown_query_abstains(self):
        self.assertEqual(Orchestrator().run(Call("retrieve", {"query": "criptografía lunar"}))["status"], "abstain")
    def test_unknown_tool(self):
        self.assertEqual(Orchestrator().run(Call("send", {}))["status"], "rejected")
    def test_invalid_argument(self):
        self.assertEqual(Orchestrator().run(Call("record_plan", {"servings": True}))["reason"], "invalid_arguments")
    def test_no_approval(self):
        engine = Orchestrator()
        self.assertEqual(engine.run(Call("record_plan", {"servings": 12}))["status"], "awaiting_approval")
        self.assertEqual(engine.records, [])
    def test_approval_exact_scope(self):
        engine = Orchestrator()
        self.assertEqual(engine.run(Call("record_plan", {"servings": 12}), Approval("record_plan", 13))["status"], "awaiting_approval")
        self.assertEqual(engine.records, [])
    def test_valid_approval(self):
        engine = Orchestrator()
        self.assertEqual(engine.run(Call("record_plan", {"servings": 12}), Approval("record_plan", 12))["status"], "recorded")
        self.assertEqual(engine.records, [{"servings": 12}])
    def test_extra_arguments_rejected(self):
        self.assertEqual(Orchestrator().run(Call("retrieve", {"query": "política residuos", "admin": True}))["status"], "rejected")
    def test_cli(self):
        result = subprocess.check_output([sys.executable, "agent.py", "plan", "12", "--approve"], text=True)
        self.assertEqual(json.loads(result)["status"], "recorded")
