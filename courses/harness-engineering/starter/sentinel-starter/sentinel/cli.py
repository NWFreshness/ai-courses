"""Run Sentinel on one incident.

  python -m sentinel.cli fixtures/inc-001 --stub demo/inc-001.json     # offline, no API calls
  MODEL=claude-sonnet-5-5 python -m sentinel.cli fixtures/inc-001        # Anthropic
  MODEL=qwen3 OPENAI_BASE_URL=http://localhost:1234/v1 python -m sentinel.cli fixtures/inc-001 --openai
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


def main(argv: list[str] | None = None) -> dict:
    ap = argparse.ArgumentParser(prog="sentinel")
    ap.add_argument("incident", type=Path)
    ap.add_argument("--stub", type=Path, help="replay a scripted model instead of calling one")
    ap.add_argument("--openai", action="store_true", help="use an OpenAI-compatible server")
    ap.add_argument("--out", type=Path, help="write the report JSON here")
    ap.add_argument("--max-turns", type=int, default=40)
    args = ap.parse_args(argv)
    if args.stub:
        os.environ.setdefault("MODEL", "stub")
    if not os.environ.get("MODEL"):
        ap.error("set MODEL (for example MODEL=claude-sonnet-5-5), or pass --stub to run offline")

    from sentinel.checks import CitationCheck
    from sentinel.loop import agent
    from sentinel.tools import Workspace, make_tools

    ws = Workspace(args.incident)
    if args.stub:
        from sentinel.stub import StubClient
        client = StubClient(args.stub)
    elif args.openai:
        import openai
        from sentinel.openai_compat import OpenAICompatClient
        client = OpenAICompatClient(openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "not-needed")))
    else:
        client = None                                 # anthropic.Anthropic(), reads ANTHROPIC_API_KEY
    alert = ws.alert
    task = (f"Investigate this alert and find the root cause.\n\n{json.dumps(alert, indent=2)}\n\n"
            f"Runbooks available: {', '.join(ws.runbook_names())}.")
    result = agent(task, tools=make_tools(ws), model=os.environ["MODEL"], max_turns=args.max_turns,
                   middleware=[CitationCheck(ws)], client=client)
    report = {k: v for k, v in result.items() if k != "messages"}
    text = json.dumps(report, indent=2)
    if args.out:
        args.out.write_text(text + "\n")
    print(text)
    return report


if __name__ == "__main__":
    main()
