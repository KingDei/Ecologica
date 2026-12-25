"""Optional OpenAI-compatible tool proposal adapter. No live provider call in CI."""
import json
import os
from urllib.request import Request, urlopen
from agent import Call

TOOLS = [{"type": "function", "function": {"name": "retrieve",
          "description": "Retrieve synthetic cafeteria policies",
          "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"], "additionalProperties": False}}},
         {"type": "function", "function": {"name": "record_plan",
          "description": "Propose a servings plan; human approval required",
          "parameters": {"type": "object", "properties": {"servings": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": ["servings"], "additionalProperties": False}}}]

def proposal(text, model, transport):
    if not isinstance(text, str) or not 0 < len(text) <= 500:
        raise ValueError("Invalid prompt")
    request = {"model": model, "messages": [
        {"role": "system", "content": "Propose at most one tool call for a fictional cafeteria. Never grant approval."},
        {"role": "user", "content": text}], "tools": TOOLS}
    raw = transport(request)
    calls = raw["choices"][0]["message"].get("tool_calls", [])
    if len(calls) != 1:
        raise ValueError("Expected exactly one tool call")
    function = calls[0]["function"]
    args = json.loads(function["arguments"])
    if not isinstance(args, dict):
        raise ValueError("Invalid tool arguments")
    return Call(function["name"], args)

def openai_transport(request):
    """Opt-in transport; use only synthetic data and a personal valid API key."""
    key = os.environ["OPENAI_API_KEY"]
    req = Request("https://api.openai.com/v1/chat/completions", data=json.dumps(request).encode(),
                  headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urlopen(req, timeout=20) as response:
        return json.load(response)
