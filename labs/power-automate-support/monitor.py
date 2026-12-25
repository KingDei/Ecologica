"""Synthetic support state machine; not a Microsoft Power Automate runtime."""
import csv
from dataclasses import dataclass, field
import json
from pathlib import Path
import sys

MAX_RETRIES = 2
SLA_MINUTES = 20

@dataclass
class Monitor:
    seen: dict = field(default_factory=dict)
    incidents: dict = field(default_factory=dict)
    history: list = field(default_factory=list)

    def ingest(self, row, minute):
        required = {"event_id", "run_id", "status", "error_class"}
        if set(row) != required or not row["event_id"] or not row["run_id"]:
            raise ValueError("Invalid event")
        status, error = row["status"], row["error_class"]
        if (status, error) not in {("failed","transient"), ("failed","permanent"), ("succeeded","")}:
            raise ValueError("Invalid classification")
        key, run = row["event_id"], row["run_id"]
        if key in self.seen:
            if self.seen[key] != row:
                raise ValueError("Conflicting event ID")
            return "duplicate"
        self.seen[key] = dict(row)
        ticket = self.incidents.get(run)
        if status == "succeeded":
            if ticket and ticket["status"] != "resolved":
                ticket.update(status="resolved", due=None)
                self.history.append({"minute":minute, "run_id":run, "action":"recovered"})
            return "success"
        if ticket and ticket["status"] != "resolved":
            if error == "permanent":
                ticket.update(status="escalated", due=None)
                self.history.append({"minute":minute, "run_id":run, "action":"escalated_permanent"})
            return "existing"
        ticket = {"run_id":run, "status":"retry_pending", "opened":minute, "attempts":0, "due":minute+5}
        self.incidents[run] = ticket
        if error == "permanent":
            ticket.update(status="escalated", due=None)
        self.history.append({"minute":minute, "run_id":run, "action":ticket["status"]})
        return ticket["status"]

    def tick(self, minute):
        actions = []
        for run, ticket in self.incidents.items():
            if ticket["status"] != "retry_pending":
                continue
            if minute - ticket["opened"] >= SLA_MINUTES:
                ticket.update(status="escalated", due=None)
                action = "escalated_sla"
            elif minute >= ticket["due"]:
                if ticket["attempts"] == MAX_RETRIES:
                    ticket.update(status="escalated", due=None)
                    action = "escalated_retries"
                else:
                    ticket["attempts"] += 1
                    ticket["due"] = minute + 5 * 2 ** (ticket["attempts"] - 1)
                    action = "retry_requested" # Does not execute a real external write.
            else:
                continue
            record = {"minute":minute,"run_id":run,"action":action}
            self.history.append(record)
            actions.append(record)
        return actions

def load_rows(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["event_id","run_id","status","error_class"]:
            raise ValueError("Invalid CSV schema")
        return list(reader)

def demo(path):
    monitor = Monitor()
    rows = load_rows(path)
    for row in rows[:-1]:
        monitor.ingest(row, 0)
    monitor.tick(5)
    monitor.ingest(rows[-1], 6)
    return {"tickets": list(monitor.incidents.values()), "history": monitor.history}

if __name__ == "__main__":
    if sys.argv[1:] != ["demo"]:
        raise SystemExit("Usage: python monitor.py demo")
    print(json.dumps(demo(Path(__file__).with_name("sample.csv")), indent=2))
