"""One example sensor: reject a report whose evidence cites ids that don't exist.

Module 5 asks you to build more (a timeline check, loop detection, an evaluator).
This one shows the shape: read the report, check it against the fixtures, and
write the rejection for the model, saying exactly what to fix.
"""
from __future__ import annotations

from sentinel.loop import Middleware
from sentinel.tools import Workspace


def last_finish_input(messages: list) -> dict:
    for block in messages[-1]["content"]:
        if getattr(block, "type", None) == "tool_use" and block.name == "finish":
            return block.input
    return {}


class CitationCheck(Middleware):
    def __init__(self, ws: Workspace):
        self.known = ws.citation_ids()

    def on_stop(self, messages: list) -> str | None:
        report = last_finish_input(messages)
        bad = [e for e in report.get("evidence", []) if e not in self.known]
        if report.get("change_id") and report["change_id"] not in self.known:
            bad.append(report["change_id"])
        if not bad:
            return None
        return (f"These ids don't exist in this incident: {', '.join(bad)}. Cite only ids you saw in "
                "tool output (log lines like L00042, hunks like c-4e1a9b2/h1, samples like M0123). "
                "Search again if you need to, then call finish with corrected evidence.")
