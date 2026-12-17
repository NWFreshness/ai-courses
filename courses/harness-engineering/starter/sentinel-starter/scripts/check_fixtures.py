"""Validate every incident in fixtures/. Exit 1 and list the problems if any.

  uv run scripts/check_fixtures.py            # all incidents
  uv run scripts/check_fixtures.py inc-002    # one
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
TS = {"type": "string", "format": "date-time"}
LINE = {"type": "object", "required": ["id", "ts", "device", "severity", "message"],
        "properties": {"id": {"type": "string", "pattern": "^L[0-9]{5}$"}, "ts": TS, "device": {"type": "string"},
                       "severity": {"type": "integer", "minimum": 0, "maximum": 7}, "message": {"type": "string"}}}
COMMIT = {"type": "object", "required": ["id", "ts", "device", "author", "message", "hunks"],
          "properties": {"id": {"type": "string", "pattern": "^c-[0-9a-f]{7}$"}, "ts": TS,
                         "hunks": {"type": "array", "minItems": 1, "items": {
                             "type": "object", "required": ["id", "section", "diff"],
                             "properties": {"id": {"type": "string", "pattern": "^c-[0-9a-f]{7}/h[0-9]+$"}}}}}}
SAMPLE = {"type": "object", "required": ["id", "t", "device", "interface", "metric", "value"],
          "properties": {"id": {"type": "string", "pattern": "^M[0-9]{4}$"}, "t": TS}}
ALERT = {"type": "object", "required": ["id", "raised_at", "source", "summary", "devices", "window"],
         "properties": {"window": {"type": "object", "required": ["start", "end"]}}}
ANSWER = {"type": "object",
          "required": ["incident", "root_cause_category", "root_cause", "change_id", "change_time",
                       "symptom_window", "no_local_cause", "required_citations"],
          "properties": {"change_id": {"type": ["string", "null"]}, "no_local_cause": {"type": "boolean"},
                         "required_citations": {"type": "array", "minItems": 1, "items": {"type": "string"}}}}


def check_incident(d: Path) -> list[str]:
    problems: list[str] = []
    def bad(msg: str): problems.append(f"{d.name}: {msg}")
    def load(rel: str):
        try:
            p = d / rel
            return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.suffix == ".jsonl" \
                else json.loads(p.read_text())
        except (OSError, json.JSONDecodeError) as e:
            bad(f"can't read {rel}: {e}")
    alert, lines, commits = load("alert.json"), load("syslog.jsonl"), load("configs/commits.json")
    mon, answer = load("monitoring.json"), load("answer.json")
    if problems:
        return problems
    samples = mon.get("samples", [])
    for name, items, schema in (("alert", [alert], ALERT), ("syslog", lines, LINE), ("commit", commits, COMMIT),
                                ("sample", samples, SAMPLE), ("answer", [answer], ANSWER)):
        for item in items:
            for e in jsonschema.Draft202012Validator(schema).iter_errors(item):
                bad(f"{name} {item.get('id', '')}: {e.message}")
    if problems:
        return problems

    w0, w1 = (datetime.fromisoformat(alert["window"][k]) for k in ("start", "end"))
    ids: dict[str, str] = {}
    def add(i: str, kind: str):
        if i in ids:
            bad(f"duplicate id {i}")
        ids[i] = kind
    prev = None
    for l in lines:
        add(l["id"], "line")
        ts = datetime.fromisoformat(l["ts"])
        if ts.tzinfo is None:
            bad(f"{l['id']} has no UTC offset")
            continue
        if not w0 <= ts <= w1:
            bad(f"{l['id']} at {l['ts']} is outside the window")
        if prev and ts < prev:
            bad(f"{l['id']} is out of time order")
        prev = ts
    for c in commits:
        add(c["id"], "commit")
        for h in c["hunks"]:
            add(h["id"], "hunk")
        if not w0 <= datetime.fromisoformat(c["ts"]) <= w1:
            bad(f"commit {c['id']} is outside the window")
    for s in samples:
        add(s["id"], "sample")

    for cite in answer["required_citations"] + answer.get("red_herrings", []):
        if cite not in ids:
            bad(f"answer cites {cite}, which doesn't exist")
    start = datetime.fromisoformat(answer["symptom_window"]["start"])
    if answer["no_local_cause"]:
        if answer["change_id"] is not None:
            bad("no_local_cause is true but change_id is set")
    else:
        commit = next((c for c in commits if c["id"] == answer["change_id"]), None)
        if commit is None:
            bad(f"change_id {answer['change_id']} isn't a commit")
        else:
            when = datetime.fromisoformat(commit["ts"])
            if answer["change_time"] != commit["ts"]:
                bad("change_time doesn't match the commit's timestamp")
            if when >= start:
                bad("the causal change doesn't precede the first symptom")
    return problems


def main(argv: list[str]) -> int:
    names = argv or sorted(p.name for p in (ROOT / "fixtures").glob("inc-*"))
    problems = [p for n in names for p in check_incident(ROOT / "fixtures" / n)]
    for p in problems:
        print(p)
    print(f"{len(names)} incidents, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
