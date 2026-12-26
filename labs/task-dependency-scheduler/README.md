# Task Dependency Scheduler Lab

AI-assisted portfolio prototype prepared 26 December 2026 for practice in software development. No professional tenure, employer work, production deployment or real customer data is represented.

## Run

From this directory with Python 3.12 (no third-party packages):

```sh
python -m unittest -v test_scheduler
python app.py --db tasks.sqlite3 --port 8768
```

Open http://127.0.0.1:8768. Load the synthetic sample, validate and save it, then reload. Edit the sample to test a cycle (e.g. make schema depend on tests), a duplicate or a missing prerequisite: validation must fail and the previous saved schedule remains visible. This is a manual browser walkthrough; automated HTTP integration tests verify the UI entry page and API, not browser interaction.

## Algorithm and data structures

Each task has a unique ID, title, integer priority 1–5 and zero or more prerequisites. The graph must be acyclic. Kahn's topological sort maintains an adjacency list for outgoing edges, a dictionary for incoming edge counts and a binary min-heap keyed by negative priority and lexical ID. Only tasks with zero unmet dependencies enter the heap. Higher priority goes first among ready tasks, lexical ID resolves ties. Reordering the input does not change the resulting order. Dependencies take precedence over priority. If there are remaining tasks when the heap empties, a cycle exists; unresolved tasks can include downstream dependents, not only cycle members.

The scheduler runs in O(V + E + V log V) time and O(V + E) space. Input validation additionally sorts each task's prerequisites; for indegree d this adds O(d log d) per task. It is a deterministic precedence ordering algorithm, not an optimal parallel schedule, elapsed-time estimator or resource allocator.

## Architecture

- `scheduler.py`: pure validation and graph algorithm.
- `storage.py`: SQLite tasks and prerequisite tables with foreign keys and atomic replacement.
- `app.py`: HTTP API and browser route.
- `index.html`: responsive HTML/JS UI, JSON editor, accessible status, schedule output.
- `test_scheduler.py`: 8 algorithm tests and 6 integration tests through actual loopback HTTP, including restart persistence, input validation, cycle rejection, and missing route.

| Endpoint | Behavior |
|---|---|
| GET / | User interface |
| GET /health | Health |
| GET /api/tasks | Saved graph |
| POST /api/tasks | Validate, calculate and replace graph atomically; body is JSON array |
| GET /api/schedule | Return ordered tasks |

Example request:
```json
[{"id":"a","title":"Schema","priority":1,"dependencies":[]},{"id":"b","title":"API","priority":5,"dependencies":["a"]}]
```

## Quality and constraints

Validation covers IDs, titles, integer priorities, duplicate edges, unknown dependencies, self-dependency and cycles. The app limits graph size to 200 tasks, request length to 100KB, and binds to localhost. All SQL receives values as parameters; the frontend renders input via textContent. SQLite transaction prevents partial replacement, while malformed graphs are rejected before writing. No auth, encryption, deployment, production hardening, concurrent edit reconciliation, load testing or real security audit; do not expose to external traffic. No external CRM or service credentials are needed.

CI: [Task Dependency Scheduler](https://github.com/KingDei/Ecologica/actions/workflows/task-dependency-scheduler.yml?query=branch%3Aportfolio%2Ftask-dependency-scheduler-lab). A successful run is evidence of test execution. 
