"""Deterministic priority-aware topological scheduling."""
from dataclasses import dataclass
from heapq import heappop, heappush


class ValidationError(ValueError):
    """Invalid task graph or cycle."""


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    priority: int
    dependencies: tuple[str, ...]

    def as_dict(self):
        return {"id": self.id, "title": self.title, "priority": self.priority,
                "dependencies": list(self.dependencies)}


def parse_tasks(raw):
    """Validate input shape and references; never silently coerce invalid data."""
    if not isinstance(raw, list) or len(raw) > 200:
        raise ValidationError("Expected a list of at most 200 tasks")
    tasks, seen = [], set()
    for item in raw:
        if not isinstance(item, dict):
            raise ValidationError("Each task must be an object")
        key = item.get("id")
        title = item.get("title")
        priority = item.get("priority")
        deps = item.get("dependencies", [])
        if not isinstance(key, str) or not key or key.strip() != key or len(key) > 40:
            raise ValidationError("Each ID must be a nonempty string up to 40 characters, without outer whitespace")
        if key in seen:
            raise ValidationError(f"Duplicate task ID: {key}")
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 120:
            raise ValidationError(f"Invalid title for {key}")
        if type(priority) is not int or not 1 <= priority <= 5:
            raise ValidationError(f"Priority for {key} must be an integer from 1 to 5")
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            raise ValidationError(f"Dependencies for {key} must be a list of IDs")
        if len(deps) != len(set(deps)):
            raise ValidationError(f"Duplicate dependency for {key}")
        if key in deps:
            raise ValidationError(f"Task {key} cannot depend on itself")
        tasks.append(Task(key, title.strip(), priority, tuple(sorted(deps))))
        seen.add(key)
    for task in tasks:
        missing = set(task.dependencies) - seen
        if missing:
            raise ValidationError(f"Unknown prerequisites for {task.id}: {', '.join(sorted(missing))}")
    return tasks


def schedule(tasks):
    """Kahn's algorithm with a heap: priority 5 first, then lexical ID."""
    by_id = {t.id: t for t in tasks}
    incoming = {t.id: len(t.dependencies) for t in tasks}
    successors = {t.id: [] for t in tasks}
    for task in tasks:
        for dependency in task.dependencies:
            successors[dependency].append(task.id)
    ready = []
    for key, n in incoming.items():
        if n == 0:
            heappush(ready, (-by_id[key].priority, key))
    result = []
    while ready:
        _, key = heappop(ready)
        result.append(by_id[key])
        for successor in successors[key]:
            incoming[successor] -= 1
            if incoming[successor] == 0:
                heappush(ready, (-by_id[successor].priority, successor))
    if len(result) != len(tasks):
        blocked = sorted(key for key, n in incoming.items() if n)
        raise ValidationError("Dependency cycle; unresolved tasks: " + ", ".join(blocked))
    return result


def validated_schedule(raw):
    tasks = parse_tasks(raw)
    return tasks, schedule(tasks)
