"""Sentinel's four task-level tools, plus finish, over one incident's fixtures.

The tools read alert.json, syslog.jsonl, configs/commits.json, monitoring.json and
runbooks/*.md. They never open answer.json: only the eval graders may read that.
"""
from __future__ import annotations

import difflib
import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property
from pathlib import Path
from typing import Any, Callable


class ToolError(Exception):
    """A mistake the model can fix. The message says how."""


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    fn: Callable[..., str] | None = None     # finish has no fn: the loop handles it

    def spec(self) -> dict:                  # the shape the Messages API expects
        return {"name": self.name, "description": self.description, "input_schema": self.input_schema}


def parse_time(value: str, arg: str) -> datetime:
    try:
        t = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise ToolError(f"{arg}={value!r} isn't a time I can read. Use ISO 8601 with an offset, "
                        "for example 2026-11-03T09:40:00-08:00.") from None
    if t.tzinfo is None:
        raise ToolError(f"{arg}={value!r} has no UTC offset. Add one, for example -08:00.")
    return t


def hhmmss(ts: str) -> str:
    return ts[11:19]


@dataclass
class Workspace:
    incident: Path
    runbooks: Path = field(default_factory=lambda: Path(os.environ.get("SENTINEL_RUNBOOKS", "runbooks")))

    @cached_property
    def alert(self) -> dict:
        return json.loads((self.incident / "alert.json").read_text())

    @cached_property
    def lines(self) -> list[dict]:
        with open(self.incident / "syslog.jsonl") as f:
            return [json.loads(l) for l in f if l.strip()]

    @cached_property
    def commits(self) -> list[dict]:
        return json.loads((self.incident / "configs" / "commits.json").read_text())

    @cached_property
    def samples(self) -> list[dict]:
        return json.loads((self.incident / "monitoring.json").read_text())["samples"]

    @cached_property
    def devices(self) -> list[str]:
        names = {l["device"] for l in self.lines} | {c["device"] for c in self.commits} \
                | {s["device"] for s in self.samples}
        return sorted(names)

    def check_device(self, device: str) -> None:
        if device not in self.devices:
            close = difflib.get_close_matches(device, self.devices, n=3, cutoff=0.5)
            hint = f" Did you mean {', '.join(close)}?" if close else ""
            raise ToolError(f"No device named {device!r}.{hint} Known devices: {', '.join(self.devices)}.")

    def window(self, since: str | None, until: str | None) -> tuple[datetime, datetime]:
        w = self.alert["window"]
        lo = parse_time(since, "since") if since else datetime.fromisoformat(w["start"])
        hi = parse_time(until, "until") if until else datetime.fromisoformat(w["end"])
        if lo > hi:
            raise ToolError(f"since ({since}) is after until ({until}). Swap them.")
        return lo, hi

    def citation_ids(self) -> set[str]:
        ids = {l["id"] for l in self.lines} | {s["id"] for s in self.samples}
        for c in self.commits:
            ids.add(c["id"])
            ids.update(h["id"] for h in c["hunks"])
        return ids

    # ---------------------------------------------------------------- the tools
    def logs_search(self, query: str = "", device: str | None = None, since: str | None = None,
                    until: str | None = None, max_severity: int = 7, limit: int = 50,
                    response_format: str = "concise") -> str:
        if device:
            self.check_device(device)
        lo, hi = self.window(since, until)
        words = query.lower().split()
        hits = [l for l in self.lines
                if (not device or l["device"] == device)
                and lo <= datetime.fromisoformat(l["ts"]) <= hi
                and l["severity"] <= max_severity
                and all(w in l["message"].lower() for w in words)]
        if not hits:
            w = self.alert["window"]
            return (f"No log lines match. Try fewer query words, drop device=, raise max_severity, "
                    f"or widen since/until (this incident's logs cover {w['start']} to {w['end']}).")
        shown = hits[:limit]
        if response_format == "detailed":
            rows = [f"{l['id']} {l['ts']} {l['device']} sev={l['severity']} {l['message']}" for l in shown]
        else:
            rows = [f"{l['id']} {hhmmss(l['ts'])} {l['device']} {l['message'][:160]}" for l in shown]
        if len(hits) > limit:
            rows.append(f"[showing {limit} of {len(hits)} matching lines, oldest first. Narrow with "
                        "device=, since=/until=, a more specific query or max_severity=4.]")
        return "\n".join(rows)

    def config_history(self, device: str | None = None, since: str | None = None,
                       until: str | None = None) -> str:
        if device:
            self.check_device(device)
        lo, hi = self.window(since, until)
        found = [c for c in self.commits if (not device or c["device"] == device)
                 and lo <= datetime.fromisoformat(c["ts"]) <= hi]
        if not found:
            return ("No config changes in that window. Widen since/until, or drop device= to see "
                    "every device that changed.")
        out = []
        for c in found:
            out.append(f"{c['id']} {c['ts']} {c['device']} by {c['author']}: {c['message']}")
            for h in c["hunks"]:
                out.append(f"  hunk {h['id']} ({h['section']}):")
                out.extend("    " + d for d in h["diff"].splitlines())
        return "\n".join(out)

    def monitoring_status(self, device: str | None = None, interface: str | None = None,
                          metric: str | None = None, since: str | None = None,
                          until: str | None = None) -> str:
        if device:
            self.check_device(device)
        lo, hi = self.window(since, until)
        rows = [s for s in self.samples if (not device or s["device"] == device)
                and (not interface or s.get("interface") == interface)
                and (not metric or s["metric"] == metric)
                and lo <= datetime.fromisoformat(s["t"]) <= hi]
        if not rows:
            metrics = sorted({s["metric"] for s in self.samples})
            return (f"No samples match. Metrics recorded here: {', '.join(metrics)}. "
                    "Check the interface name, or widen since/until.")
        # Collapse runs of the same value so a day of samples fits in a few lines.
        series: dict[tuple, list[dict]] = {}
        for s in rows:
            series.setdefault((s["device"], s.get("interface"), s["metric"]), []).append(s)
        out = []
        for (dev, intf, met), ss in series.items():
            out.append(f"{dev}{' ' + intf if intf else ''} {met}:")
            run = [ss[0]]
            for s in ss[1:] + [None]:
                if s is not None and same_run([r["value"] for r in run], s["value"]):
                    run.append(s)
                    continue
                vals = [r["value"] for r in run]
                shown = run[0]["value"] if len(set(map(str, vals))) == 1 else f"{min(vals)}..{max(vals)}"
                out.append(f"  {shown} from {run[0]['t']} to {run[-1]['t']} "
                           f"({len(run)} samples, first {run[0]['id']})")
                run = [s] if s is not None else []
        if len(out) > 120:
            out = out[:120] + [f"[{len(out) - 120} more lines. Filter by device=, interface= or metric=.]"]
        return "\n".join(out)

    def runbook_read(self, name: str) -> str:
        path = self.runbooks / f"{name}.md"
        if not path.is_file():
            raise ToolError(f"No runbook named {name!r}. Available: {', '.join(self.runbook_names())}.")
        return path.read_text()

    def runbook_names(self) -> list[str]:
        return sorted(p.stem for p in self.runbooks.glob("*.md"))


def same_run(run: list, v: Any) -> bool:
    """Does v belong with the run so far? Text must match. Numbers group if they're all small
    (10 or less) or within a 5x band; zero never groups with non-zero."""
    def num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
    if not (num(v) and all(num(x) for x in run)):
        return all(x == v for x in run)
    vals = run + [v]
    if any(x == 0 for x in vals) and not all(x == 0 for x in vals):
        return False
    if max(vals) <= 10:
        return True
    return min(vals) > 0 and max(vals) / min(vals) <= 5


TIME = {"type": "string", "description": "ISO 8601 with offset, e.g. 2026-11-03T09:40:00-08:00"}

FINISH_SCHEMA = {
    "type": "object",
    "properties": {
        "root_cause": {"type": "string", "minLength": 20},
        "root_cause_category": {"type": "string", "enum": [
            "config_change", "hardware_failure", "upstream_outage", "capacity", "software_bug", "unknown"]},
        "change_id": {"type": ["string", "null"],
                      "description": "The config commit that caused it, or null if no local change explains it"},
        "timeline": {"type": "array", "minItems": 1, "items": {
            "type": "object", "properties": {"time": TIME, "event": {"type": "string"}},
            "required": ["time", "event"]}},
        "evidence": {"type": "array", "minItems": 1, "items": {"type": "string"},
                     "description": "Ids you saw in tool output: L00042, c-4e1a9b2/h1, M0123"},
        "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
        "next_step": {"type": "string"},
    },
    "required": ["root_cause", "root_cause_category", "change_id", "timeline", "evidence", "confidence"],
    "additionalProperties": False,
}


def make_tools(ws: Workspace) -> list[Tool]:
    return [
        Tool("logs_search",
             "Search this incident's syslog. Returns matching lines oldest first, each with its line id "
             "(cite these). All query words must appear. Use device and since/until to narrow; "
             "max_severity=4 keeps warnings and worse. Not for config changes: use config_history.",
             {"type": "object", "properties": {
                 "query": {"type": "string"}, "device": {"type": "string"}, "since": TIME, "until": TIME,
                 "max_severity": {"type": "integer", "minimum": 0, "maximum": 7},
                 "limit": {"type": "integer", "minimum": 1, "maximum": 200},
                 "response_format": {"type": "string", "enum": ["concise", "detailed"]}},
              "additionalProperties": False},
             ws.logs_search),
        Tool("config_history",
             "List config commits in a time window, with each commit's diff hunks and hunk ids (cite "
             "these). Omit device to see every device that changed.",
             {"type": "object", "properties": {"device": {"type": "string"}, "since": TIME, "until": TIME},
              "additionalProperties": False},
             ws.config_history),
        Tool("monitoring_status",
             "Monitoring samples (reachability, oper_status, util_pct, loss_pct, latency_ms, rx_mbps) "
             "collapsed into runs of the same value, with the first sample id of each run (cite these).",
             {"type": "object", "properties": {
                 "device": {"type": "string"}, "interface": {"type": "string"}, "metric": {"type": "string"},
                 "since": TIME, "until": TIME}, "additionalProperties": False},
             ws.monitoring_status),
        Tool("runbook_read",
             "Read one runbook by name. Available: " + ", ".join(ws.runbook_names() or ["(none found)"]),
             {"type": "object", "properties": {"name": {"type": "string"}},
              "required": ["name"], "additionalProperties": False},
             ws.runbook_read),
        Tool("finish",
             "Call once, on its own, when the investigation is done. Cite ids you actually saw. If no "
             "local change explains the incident, set change_id to null and say what to do instead.",
             FINISH_SCHEMA),
    ]


class _LazyTools(list):
    """TOOLS for the incident in $SENTINEL_INCIDENT, built on first use."""
    def _load(self):
        if not super().__len__():
            ws = Workspace(Path(os.environ.get("SENTINEL_INCIDENT", "fixtures/inc-001")))
            self.extend(make_tools(ws))
    def __iter__(self): self._load(); return super().__iter__()
    def __len__(self): self._load(); return super().__len__()
    def __getitem__(self, i): self._load(); return super().__getitem__(i)


TOOLS: list[Tool] = _LazyTools()
