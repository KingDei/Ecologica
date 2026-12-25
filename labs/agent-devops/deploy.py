"""Local deployment controller with real loopback HTTP probes."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import threading
import tempfile
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from service import RELEASES, make_server

def probe(release):
    with make_server(release) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                with urlopen(base + "/health", timeout=2) as resp:
                    health = json.load(resp)
                    if health != {"release":release, "healthy":True}:
                        return False, "health_mismatch"
                request = Request(base + "/agent", b'{"query":"status"}',
                                  {"Content-Type":"application/json"}, method="POST")
                with urlopen(request, timeout=2) as resp:
                    body = json.load(resp)
                    return body == {"answer":"Synthetic agent available", "release":release}, resp.status
            except HTTPError as exc:
                return False, exc.code
            except (URLError, TimeoutError, ValueError, OSError):
                return False, "probe_error"
        finally:
            server.shutdown()
            thread.join()

def active(state):
    path = state / "active.json"
    return json.loads(path.read_text())["active"] if path.exists() else None

def log(state, event, **fields):
    with (state / "events.jsonl").open("a") as file:
        file.write(json.dumps({"time":datetime.now(timezone.utc).isoformat(),
                               "event":event, **fields}) + "\n")

def promote(state, release):
    with tempfile.NamedTemporaryFile("w", dir=state, delete=False) as file:
        json.dump({"active":release}, file)
        tmp = Path(file.name)
    tmp.replace(state / "active.json")

def deploy(state, candidate):
    state.mkdir(parents=True, exist_ok=True)
    previous = active(state)
    log(state,"candidate_started", release=candidate, previous=previous)
    ok, status = probe(candidate)
    if ok:
        promote(state, candidate)
        log(state,"promoted", release=candidate, probe=status)
        return True
    log(state,"probe_failed", release=candidate, probe=status)
    if previous is None:
        log(state,"rollback_unavailable", release=candidate)
    else:
        restored, check = probe(previous)
        log(state,"rollback_verified" if restored else "rollback_failed", release=previous, probe=check)
    return False

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--state", type=Path, required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    launch = sub.add_parser("deploy")
    launch.add_argument("release", choices=RELEASES)
    sub.add_parser("status")
    sub.add_parser("logs")
    a = p.parse_args()
    if a.cmd == "deploy":
        result = deploy(a.state, a.release)
        print(json.dumps({"promoted":result, "active":active(a.state)}))
        return 0 if result else 2
    if a.cmd == "status":
        print(json.dumps({"active":active(a.state)}))
    else:
        path = a.state / "events.jsonl"
        print(path.read_text() if path.exists() else "")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
