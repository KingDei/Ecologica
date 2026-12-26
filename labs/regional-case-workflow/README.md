# Regional Case Workflow Lab

An AI-assisted, synthetic portfolio project initiated December 26, 2026. It demonstrates a small internal case management platform, not production work or employment for Ruvixx. All business rules and records are fictional, and no real client information is needed.

## Problem
An operations team needs one place to record incoming cases from multiple regions, assign a consistent queue and language, filter work by region and status, and follow a controlled review process with a history. References can be reused by different regions but must not duplicate within the same region.

## Run locally (Python 3.12, no packages)
```bash
python -m unittest -v test_workflow
python app.py --db demo.sqlite3 --port 8766
```
Open http://127.0.0.1:8766. Choose Colombia and create DEMO-101. Choose Brazil, set client code TEST-01 and create DEMO-101 again. View either case, advance to in_review, then resolved, enter an audit reason each time. Filter the queue by region/status. Retest a duplicate in Colombia: it returns a clear conflict and preserves the original. Stop the server with Ctrl-C. Use a new database file to reset the demo.

## Design and rules
Python's standard-library HTTP server exposes REST endpoints and a browser dashboard. SQLite enforces uniqueness on the normalized (region, reference) composite key, persists user-entered synthetic cases, and atomically records status updates and history. The browser uses fetch and textContent rather than injecting case text as HTML.

| Region | Queue | Language | Client code |
|---|---|---|---|
| CO | LATAM | es | optional |
| BR | BRAZIL | pt | required |
| IN | INDIA | en | required |

State flow: new → in_review → resolved → in_review (reopened). Each transition requires a reason; direct new → resolved is blocked. This is a demonstration of adaptable regional defaults, not a claim about actual regulation or operations.

## API
- GET /health
- GET /api/policies
- GET /api/cases?region=BR&status=in_review
- POST /api/cases: `{"region":"BR","reference":"DEMO-101","summary":"Synthetic issue","client_code":"TEST-01"}`
- GET /api/cases/{id}: record and audit history
- PATCH /api/cases/{id}: `{"status":"in_review","note":"Start review"}`

Errors: 400 invalid input, 404 missing case or route, 409 duplicate reference or forbidden state transition. Query values are parameterized. The database is created automatically and does not contain seeded personal data.

## Review and evidence
See [delivery notes](DELIVERY.md) for feature requirements, regression scenario, trade-offs, and AI assistance. Ten automated tests through real HTTP cover entry page, regional policies, routing, required fields, duplicate regression, validation, state flow, invalid transitions, filters, and persistence. [CI workflow](https://github.com/KingDei/Ecologica/actions/workflows/regional-case-workflow.yml?query=branch%3Aportfolio%2Fregional-case-workflow-lab) is the execution record; results count as passing only if the run completes successfully.

## Limits
Local demo only; no authentication/authorization, encryption, CSRF protection, production deployment, external CRM/API or client communication. No automated browser interaction test (HTTP checks the UI entry page); browser steps are provided for manual review. Policy changes currently require a code edit, and there is no tenant isolation or production migration path. The prototype is intentionally not a compliance or legal decision engine.
