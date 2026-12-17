"""A scripted stand-in for client.messages.create, so tests and demos cost nothing.

The script is a list of turns, each shaped like a Messages API response:
  {"content": [{"type": "text", "text": "..."},
               {"type": "tool_use", "id": "t1", "name": "logs_search", "input": {...}}],
   "stop_reason": "tool_use",
   "usage": {"input_tokens": 1200, "output_tokens": 80}}

Like the real API, the stub refuses a conversation that breaks the tool-use contract:
every tool_use must be answered by exactly one tool_result in the next user message,
with the results before any text. A loop with that bug fails here, offline, instead of
with an HTTP 400 in production.
"""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any


class ProtocolError(Exception):
    """What the real API would reject with a 400."""


def _get(block: Any, key: str, default=None):
    return block.get(key, default) if isinstance(block, dict) else getattr(block, key, default)


def check_protocol(messages: list) -> None:
    if not messages or messages[0]["role"] != "user":
        raise ProtocolError("The first message must come from the user.")
    for i, msg in enumerate(messages):
        if i and msg["role"] == messages[i - 1]["role"]:
            raise ProtocolError(f"Messages {i - 1} and {i} are both from {msg['role']}.")
        if msg["role"] != "assistant":
            continue
        asked = [_get(b, "id") for b in msg["content"] if _get(b, "type") == "tool_use"]
        if not asked:
            continue
        if i + 1 == len(messages):
            raise ProtocolError(f"tool_use ids {asked} have no tool_result after them.")
        reply = messages[i + 1]["content"]
        blocks = reply if isinstance(reply, list) else [{"type": "text", "text": reply}]
        types = [_get(b, "type") for b in blocks]
        n = types.count("tool_result")
        if types[:n] != ["tool_result"] * n:
            raise ProtocolError(f"Message {i + 1}: tool_result blocks must come before any text.")
        answered = [_get(b, "tool_use_id") for b in blocks[:n]]
        if sorted(answered) != sorted(asked):
            raise ProtocolError(f"Message {i + 1}: tool_use ids {asked} were answered by {answered}; "
                                "each needs exactly one tool_result.")


def _block(d: dict) -> SimpleNamespace:
    return SimpleNamespace(**d)


class StubClient:
    def __init__(self, script: list[dict] | str | Path, strict: bool = True):
        if not isinstance(script, list):
            script = json.loads(Path(script).read_text())
        self.script, self.strict, self.requests = list(script), strict, []
        self.messages = self                     # so callers can write client.messages.create(...)

    def create(self, **kwargs) -> SimpleNamespace:
        if self.strict:
            check_protocol(kwargs["messages"])
        self.requests.append({**kwargs, "messages": list(kwargs["messages"])})   # snapshot
        if not self.script:
            raise RuntimeError("The stub's script ran out of turns.")
        turn = self.script.pop(0)
        usage = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 0,
                 "cache_read_input_tokens": 0, **turn.get("usage", {})}
        return SimpleNamespace(content=[_block(b) for b in turn["content"]],
                               stop_reason=turn.get("stop_reason", "tool_use"),
                               usage=SimpleNamespace(**usage))
