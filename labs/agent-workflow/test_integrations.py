import unittest
from unittest.mock import Mock
from integrated_demo import demo
from provider import proposal
from agent import Orchestrator
from integration import synthetic_system, post_plan, get_plans
from urllib.error import HTTPError

class IntegratedTests(unittest.TestCase):
    def test_unauthorized_entrypoint(self):
        result = demo()
        self.assertEqual(result["sources"][0]["source"], "P-001")
        self.assertEqual(result["decision"]["status"], "awaiting_approval")
        self.assertIsNone(result["delivery"])
        self.assertEqual(result["after"], [])

    def test_approved_entrypoint_and_retry(self):
        result = demo(True)
        self.assertEqual(result["before"], [])
        self.assertEqual(result["after"], [{"event_id": "demo-001", "servings": 12}])
        self.assertEqual(result["delivery"], {"duplicate": False})
        self.assertEqual(result["duplicate_delivery"], {"duplicate": True})

    def test_mocked_llm_cannot_approve(self):
        transport = Mock(return_value={"choices": [{"message": {"tool_calls": [
            {"function": {"name": "record_plan", "arguments": '{"servings":12}'}}]}}]})
        call = proposal("fictional request", "test-model", transport)
        self.assertEqual(Orchestrator().run(call)["status"], "awaiting_approval")
        self.assertEqual(len(transport.call_args.args[0]["tools"]), 2)

    def test_webhook_conflict(self):
        with synthetic_system() as base:
            first = {"status": "recorded", "record": {"servings": 12}}
            post_plan(base, first, "one")
            different = {"status": "recorded", "record": {"servings": 13}}
            with self.assertRaises(HTTPError) as error:
                post_plan(base, different, "one")
            self.assertEqual(error.exception.code, 409)
            self.assertEqual(get_plans(base), [{"event_id": "one", "servings": 12}])
