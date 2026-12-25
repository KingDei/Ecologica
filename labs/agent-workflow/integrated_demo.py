import argparse
import asyncio
import json
from agent import Approval, Call, Orchestrator
from integration import synthetic_system, post_plan, get_plans
from mcp_demo import retrieve
from provider import proposal, openai_transport

def demo(approve=False, live_model=None):
    sources = asyncio.run(retrieve("política de residuos"))
    if live_model:
        call = proposal("Propón planificar 12 raciones ficticias.", live_model, openai_transport)
    else:
        call = Call("record_plan", {"servings": 12})
    # Explicit approval is scoped to the actual fixed synthetic proposal.
    approval = Approval("record_plan", 12) if approve else None
    decision = Orchestrator().run(call, approval)
    with synthetic_system() as base:
        before = get_plans(base)
        delivery = post_plan(base, decision, "demo-001")
        duplicate = post_plan(base, decision, "demo-001")
        after = get_plans(base)
    return {"sources": sources, "decision": decision, "before": before,
            "delivery": delivery, "duplicate_delivery": duplicate, "after": after}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--approve", action="store_true")
    p.add_argument("--live-model", help="Optional OpenAI model; sends only fixed fictional prompt")
    args = p.parse_args()
    print(json.dumps(demo(args.approve, args.live_model), ensure_ascii=False, indent=2))
