"""Offline demonstration: deterministic orchestration, not a real LLM or MCP."""
import argparse
import json
import re
import unicodedata
from dataclasses import dataclass, field

CORPUS = {
    "P-001": "Política de residuos: pesar restos de platos separados de pérdidas de cocina.",
    "P-002": "Política de privacidad: registrar únicamente cantidades agregadas sin nombres.",
    "P-003": "Planificación: los cambios de raciones requieren aprobación humana previa.",
}
STOP = {"de", "la", "el", "los", "las", "y", "es", "cual", "que", "un", "una"}

def tokens(text):
    plain = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", plain)) - STOP

def search(query):
    if not isinstance(query, str) or not query.strip() or len(query) > 500:
        raise ValueError("Invalid query")
    words = tokens(query)
    scored = [(len(words & tokens(body)), source, body) for source, body in CORPUS.items()]
    return [{"source": source, "text": body} for score, source, body in sorted(scored, reverse=True) if score >= 2][:3]

@dataclass(frozen=True)
class Call:
    tool: str
    args: dict

@dataclass(frozen=True)
class Approval:
    tool: str
    servings: int

@dataclass
class Orchestrator:
    records: list = field(default_factory=list)
    events: list = field(default_factory=list)

    def run(self, call, approval=None):
        self.events.append("requested")
        if call.tool == "retrieve":
            if set(call.args) != {"query"}:
                return self.reject("invalid_arguments")
            try:
                sources = search(call.args["query"])
            except ValueError:
                return self.reject("invalid_arguments")
            self.events.append("retrieved")
            return {"status": "answered" if sources else "abstain", "sources": sources, "events": self.events.copy()}
        if call.tool != "record_plan":
            return self.reject("unknown_tool")
        if set(call.args) != {"servings"} or type(call.args["servings"]) is not int or not 1 <= call.args["servings"] <= 1000:
            return self.reject("invalid_arguments")
        servings = call.args["servings"]
        self.events.append("awaiting_approval")
        if approval != Approval("record_plan", servings):
            return {"status": "awaiting_approval", "proposal": {"servings": servings}, "events": self.events.copy()}
        self.events.append("approved")
        self.records.append({"servings": servings})
        self.events.append("recorded")
        return {"status": "recorded", "record": self.records[-1], "events": self.events.copy()}

    def reject(self, reason):
        self.events.append("rejected")
        return {"status": "rejected", "reason": reason, "events": self.events.copy()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    ask = sub.add_parser("ask")
    ask.add_argument("query")
    plan = sub.add_parser("plan")
    plan.add_argument("servings", type=int)
    plan.add_argument("--approve", action="store_true", help="Explicit human approval for this exact plan")
    args = parser.parse_args()
    engine = Orchestrator()
    if args.cmd == "ask":
        result = engine.run(Call("retrieve", {"query": args.query}))
    else:
        approval = Approval("record_plan", args.servings) if args.approve else None
        result = engine.run(Call("record_plan", {"servings": args.servings}), approval)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
