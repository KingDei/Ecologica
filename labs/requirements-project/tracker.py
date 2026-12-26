"""Validate a synthetic requirements register and render a Markdown handoff."""
from __future__ import annotations

import argparse
import heapq
import json
from pathlib import Path

PRIORITIES = {"Must": 0, "Should": 1, "Could": 2, "Wont": 3}
STATUSES = {"Borrador", "En aclaración", "Listo para desarrollo", "Pendiente de confirmación", "Implementado", "Aceptado"}
TEST_STATUSES = {"No ejecutado", "Aprobado", "Fallido", "Bloqueado"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, names):
    require(isinstance(obj, dict), "Se esperaba un objeto")
    for name in names:
        require(isinstance(obj.get(name), str) and obj[name].strip(), f"Campo obligatorio: {name}")


def unique_ids(items):
    require(isinstance(items, list), "Se esperaba una lista")
    ids = set()
    for item in items:
        fields(item, ["id"])
        require(item["id"] not in ids, f"ID duplicado: {item['id']}")
        ids.add(item["id"])
    return ids


def ordered_requirements(requirements):
    by_id = {r["id"]: r for r in requirements}
    dependents = {i: [] for i in by_id}
    indegree = {i: 0 for i in by_id}
    for r in requirements:
        dependencies = r.get("dependencies")
        require(isinstance(dependencies, list) and all(isinstance(x, str) for x in dependencies), f"Dependencias inválidas: {r['id']}")
        require(len(set(dependencies)) == len(dependencies), f"Dependencia duplicada: {r['id']}")
        for dep in dependencies:
            require(dep in by_id and dep != r["id"], f"Dependencia desconocida o propia: {dep}")
            dependents[dep].append(r["id"])
            indegree[r["id"]] += 1
    ready = [(PRIORITIES[r["priority"]], r["id"]) for r in requirements if indegree[r["id"]] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        _, rid = heapq.heappop(ready)
        order.append(by_id[rid])
        for child in dependents[rid]:
            indegree[child] -= 1
            if indegree[child] == 0:
                heapq.heappush(ready, (PRIORITIES[by_id[child]["priority"]], child))
    require(len(order) == len(requirements), "Ciclo de dependencias")
    return order


def validate(data):
    require(isinstance(data, dict), "Registro debe ser objeto")
    project = data.get("project")
    fields(project, ["id", "title", "client", "objective", "owner", "sponsor"])
    for name in ("scope", "outOfScope"):
        values = project.get(name)
        require(isinstance(values, list) and values and all(isinstance(v, str) and v.strip() for v in values), f"Alcance inválido: {name}")
    reqs = data.get("requirements")
    req_ids = unique_ids(reqs)
    require(reqs, "No hay requisitos")
    criteria = {}
    statuses = {}
    for r in reqs:
        fields(r, ["title", "source", "problem", "value", "story", "priority", "owner", "status"])
        require(r["priority"] in PRIORITIES, "Prioridad inválida")
        require(r["status"] in STATUSES, "Estado inválido")
        require(type(r.get("estimate")) is int and r["estimate"] > 0, "Estimación inválida")
        ac = r.get("criteria")
        ids = unique_ids(ac)
        require(ids, "Requisito sin criterio de aceptación")
        require(not ids.intersection(criteria), "Criterio duplicado")
        for c in ac:
            fields(c, ["given", "when", "then"])
            criteria[c["id"]] = r["id"]
        statuses[r["id"]] = r["status"]
    ordered = ordered_requirements(reqs)
    by_id = {r["id"]:r for r in reqs}
    for r in reqs:
        if r["priority"] == "Must":
            require(all(by_id[d]["priority"] == "Must" for d in r["dependencies"]), "Must depende de un requisito fuera de MVP")
    tests = data.get("tests")
    unique_ids(tests)
    covered = {}
    for t in tests:
        fields(t, ["criterion", "method", "expected", "status"])
        require(t["criterion"] in criteria, "Prueba sin criterio válido")
        require(t["status"] in TEST_STATUSES, "Estado de prueba inválido")
        covered.setdefault(t["criterion"], []).append(t)
    require(set(covered) == set(criteria), "Criterio sin caso de prueba")
    # This repository is a documentation exercise: acceptance needs real evidence.
    require(all(t["status"] == "No ejecutado" for t in tests), "No atribuir ejecución a casos hipotéticos")
    require(not set(statuses.values()).intersection({"Implementado", "Aceptado"}), "No atribuir implementación o aceptación real")
    changes = data.get("changes")
    unique_ids(changes)
    for c in changes:
        fields(c, ["description", "impact", "decision", "owner", "next"])
        refs = c.get("requirements")
        require(isinstance(refs, list) and refs and all(isinstance(x, str) and x in req_ids for x in refs), "Cambio sin requisito válido")
        require(c["decision"] in {"Pendiente", "Aprobado (simulado)", "Rechazado (simulado)"}, "Decisión inválida")
    raid = data.get("raid")
    unique_ids(raid)
    for item in raid:
        fields(item, ["type", "description", "impact", "owner", "response", "status"])
        require(item["type"] in {"Riesgo", "Supuesto", "Incidencia", "Dependencia"}, "Tipo RAID inválido")
    return ordered, covered


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def row(*values):
    return "| " + " | ".join(map(cell, values)) + " |"


def render(data):
    reqs, coverage = validate(data)
    p = data["project"]
    mvp = [r for r in reqs if r["priority"] == "Must"]
    ready = sum(r["status"] == "Listo para desarrollo" for r in reqs)
    lines = ["# Reporte de coordinación", "", "**Caso ficticio. No es evidencia de entrega ni de aceptación real.**", "", f"Proyecto: {p['title']}", f"Objetivo: {p['objective']}", f"Responsable simulado: {p['owner']}", "", f"Requisitos: {len(reqs)} | Listos documentalmente: {ready} | MVP estimado: {sum(r['estimate'] for r in mvp)} puntos | Criterios con caso propuesto: {len(coverage)} | Pruebas de aplicación ejecutadas: 0", "", "## Backlog en orden de precedencia", row("ID","Prioridad","Título","Puntos","Estado","Dependencias"), row("---","---","---","---","---","---")]
    for r in reqs:
        lines.append(row(r["id"],r["priority"],r["title"],r["estimate"],r["status"],", ".join(r["dependencies"]) or "Ninguna"))
    lines += ["", "## Historias y criterios de aceptación"]
    for r in reqs:
        lines += ["", f"### {r['id']} — {r['title']}", r["story"], ""]
        for c in r["criteria"]:
            lines.append(f"- {c['id']}: Dado {c['given']}; cuando {c['when']}; entonces {c['then']}")
    lines += ["", "## Trazabilidad", row("Requisito","Criterio","Prueba","Estado"), row("---","---","---","---")]
    for r in reqs:
        for c in r["criteria"]:
            for t in coverage[c["id"]]:
                lines.append(row(r["id"], c["id"], t["id"], t["status"]))
    lines += ["", "## Cambios", row("ID","Descripción","Impacto","Decisión","Responsable","Siguiente paso"), row("---","---","---","---","---","---")]
    for c in data["changes"]:
        lines.append(row(c["id"],c["description"],c["impact"],c["decision"],c["owner"],c["next"]))
    lines += ["", "## RAID", row("ID","Tipo","Descripción","Impacto","Responsable","Respuesta","Estado"), row("---","---","---","---","---","---","---")]
    for r in data["raid"]:
        lines.append(row(r["id"],r["type"],r["description"],r["impact"],r["owner"],r["response"],r["status"]))
    return "\n".join(lines)+"\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        report = render(data)
        if args.output:
            args.output.write_text(report, encoding="utf-8")
        else:
            print(report, end="")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error de validación: {exc}\n")


if __name__ == "__main__":
    main()
