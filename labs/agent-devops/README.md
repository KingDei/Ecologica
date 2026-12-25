# Agent Service · DevOps Lab

An AI-assisted local portfolio exercise using a synthetic agent workload. No customers, secrets, real LLM calls, AWS resources, or production deployments. This is a disposable, single-host lab, not employment experience. Git history shows the actual development date.

## What it demonstrates
Versioned release manifests, local HTTP health checks, controlled rollout, automatic rollback to a known working version, structured logs, incident diagnosis, and CI review gates. The local service implements a deterministic fictional agent; it does not invoke an LLM provider.

## Run locally
Requires Python 3.11+. Linux/macOS shell:
```sh
python deploy.py --state .demo deploy good
python deploy.py --state .demo deploy broken
python deploy.py --state .demo status
python deploy.py --state .demo logs
python -m unittest -v
```
The second command intentionally returns 2: the candidate health check returns 503. The last known good release remains active in the local manifest. The service process is ephemeral and stops after validation; this demonstrates a deployment controller, not a continuously serving production cluster. To observe the selected release directly:
```sh
python service.py --state .demo --port 8080
curl http://127.0.0.1:8080/health
curl -H 'Content-Type: application/json' -d '{"query":"status"}' http://127.0.0.1:8080/agent
```
Use Ctrl-C to stop. Never bind this demo to a public interface.

## Incident runbook (English)
1. Detect: a candidate reports HTTP 503 or fails the health probe; find the `probe_failed` event.
2. Scope: inspect `status` (active vs failed release), then `logs`; capture timestamp, release ID, HTTP status, and symptom. Never log tokens or real payloads.
3. Mitigate: the controller preserves the previous active version and re-probes it, recording `rollback_verified` or `rollback_failed`; on first deployment failure, it reports no stable version.
4. Verify: rerun status/health and check that the active version responds with 200. Re-run regression tests before trying a new candidate. Escalate if the prior version also fails; do not claim service restored.
5. Communicate: "Candidate rejected by health gate; previous release verified; no live user impact in this lab." In production, distinguish observed availability from inferred impact.

## Pull request/release checklist
- Small scoped changes and linked reproduction steps; review the diff for credentials, sensitive data, unsafe defaults, dependency and schema changes.
- Unit and CLI tests green; test rollback and verify structured logs. Capture a release identifier and a known-good fallback.
- Do not merge or deploy on failing checks. Obtain human code review and environment-specific approval for actual releases.
- Publish decision notes and rollback evidence. CI is configured for pushes on the isolated lab branch and PRs affecting the lab; no PR has to be merged to demonstrate it.

## Independent review exercise
Eduardo should execute the runbook, explain why the failed deployment does not replace the stable state, review an actual diff, then modify a health failure and submit a personally verified test commit. AI-assisted scaffolding alone is not independent professional experience.

## Limits
Local file manifest and atomic replace, not an AWS deployment, no IaC, real rolling updates, concurrency, authentication, TLS, production monitoring, or cloud permissions. HTTP probe is real over loopback; synthetic fault is deliberate. No time-on-job or production SLA is implied.
