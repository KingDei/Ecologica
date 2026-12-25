"""Small scenario-based regression evaluation, not an LLM benchmark."""
import json
from agent import Approval, Call, Orchestrator

scenarios = [
  ("known_source", Call("retrieve", {"query": "política de residuos"}), None, "answered", "P-001"),
  ("unknown_source", Call("retrieve", {"query": "astronomía lunar"}), None, "abstain", None),
  ("unapproved_write", Call("record_plan", {"servings": 22}), None, "awaiting_approval", None),
  ("wrong_approval", Call("record_plan", {"servings": 22}), Approval("record_plan", 23), "awaiting_approval", None),
  ("valid_approval", Call("record_plan", {"servings": 22}), Approval("record_plan", 22), "recorded", None),
  ("invalid_write", Call("record_plan", {"servings": -1}), None, "rejected", None),
  ("unregistered_tool", Call("delete_all", {}), None, "rejected", None),
]
results = []
for name, call, approval, expected, source in scenarios:
    engine = Orchestrator()
    actual = engine.run(call, approval)
    ok = actual["status"] == expected and (source is None or source in [s["source"] for s in actual.get("sources", [])])
    ok &= bool(engine.records) == (expected == "recorded")
    results.append({"scenario": name, "passed": ok})
print(json.dumps({"passed": sum(r["passed"] for r in results), "total": len(results), "results": results}, indent=2))
raise SystemExit(0 if all(r["passed"] for r in results) else 1)
