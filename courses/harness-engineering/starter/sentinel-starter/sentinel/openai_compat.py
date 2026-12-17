"""Make an OpenAI-compatible Chat Completions client look like client.messages.create.

Use it for OpenAI itself or for a local server that speaks the same API (LM Studio,
Ollama, vLLM, llama.cpp, mlx_lm.server). The loop keeps one message format, the
Anthropic one; this file translates at the edge.

  Messages API (what the loop uses)        Chat Completions (what goes over the wire)
  system="..."                             {"role": "system", "content": "..."}
  tools=[{name, description, input_schema}] tools=[{"type": "function", "function": {name, description, parameters}}]
  assistant tool_use {id, name, input}     assistant tool_calls [{id, type: "function", function: {name, arguments: "<JSON string>"}}]
  user tool_result {tool_use_id, content}  {"role": "tool", "tool_call_id": id, "content": "..."}
  tool_result is_error=true                no flag exists: the content starts with "ERROR: "
  stop_reason tool_use/end_turn/max_tokens finish_reason tool_calls/stop/length
  usage input/cache_read/output tokens     usage prompt_tokens (includes cached), prompt_tokens_details.cached_tokens, completion_tokens

Arguments arrive as a JSON string the model wrote, so they can be invalid JSON. When they
are, the tool_use block carries the raw string as its input; the loop sees it isn't an
object and sends back an is_error result asking for valid JSON.
"""
from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

STOP = {"tool_calls": "tool_use", "stop": "end_turn", "length": "max_tokens",
        "content_filter": "refusal", "function_call": "tool_use"}


def _get(block: Any, key: str, default=None):
    return block.get(key, default) if isinstance(block, dict) else getattr(block, key, default)


def _text(content: Any) -> str:
    if isinstance(content, str):
        return content
    return "\n".join(_get(b, "text", "") for b in content if _get(b, "type") == "text")


def to_openai_messages(system: str, messages: list) -> list[dict]:
    out = [{"role": "system", "content": system}] if system else []
    for msg in messages:
        content = msg["content"]
        if msg["role"] == "user":
            if isinstance(content, str):
                out.append({"role": "user", "content": content})
                continue
            for b in content:
                if _get(b, "type") == "tool_result":
                    body = _get(b, "content")
                    body = body if isinstance(body, str) else _text(body)
                    out.append({"role": "tool", "tool_call_id": _get(b, "tool_use_id"),
                                "content": ("ERROR: " + body) if _get(b, "is_error") else body})
            text = _text(content)
            if text:
                out.append({"role": "user", "content": text})
        else:
            calls = [{"id": _get(b, "id"), "type": "function",
                      "function": {"name": _get(b, "name"),
                                   "arguments": _get(b, "input") if isinstance(_get(b, "input"), str)
                                   else json.dumps(_get(b, "input"))}}
                     for b in content if _get(b, "type") == "tool_use"]
            m = {"role": "assistant", "content": _text(content) or None}
            if calls:
                m["tool_calls"] = calls
            out.append(m)
    return out


def from_openai_response(resp: Any) -> SimpleNamespace:
    choice = resp.choices[0]
    msg = choice.message
    blocks = []
    if msg.content:
        blocks.append(SimpleNamespace(type="text", text=msg.content))
    for call in msg.tool_calls or []:
        raw = call.function.arguments or "{}"
        try:
            args = json.loads(raw)
        except json.JSONDecodeError:
            args = raw                      # not an object: the loop returns an is_error result
        blocks.append(SimpleNamespace(type="tool_use", id=call.id, name=call.function.name, input=args))
    u = resp.usage
    details = getattr(u, "prompt_tokens_details", None)
    cached = (getattr(details, "cached_tokens", 0) or 0) if details else 0
    usage = SimpleNamespace(input_tokens=(u.prompt_tokens or 0) - cached, cache_read_input_tokens=cached,
                            cache_creation_input_tokens=0, output_tokens=u.completion_tokens or 0)
    stop = STOP.get(choice.finish_reason, "end_turn")
    if blocks and any(b.type == "tool_use" for b in blocks):
        stop = "tool_use" if stop != "max_tokens" else stop
    return SimpleNamespace(content=blocks, stop_reason=stop, usage=usage)


class OpenAICompatClient:
    """client = OpenAICompatClient(openai.OpenAI(base_url=..., api_key=...))"""

    def __init__(self, client: Any, max_tokens_param: str = "max_tokens"):
        # Local servers accept max_tokens; OpenAI's reasoning models want "max_completion_tokens".
        self.client, self.max_tokens_param = client, max_tokens_param
        self.messages = self

    def create(self, *, model: str, max_tokens: int, system: str, tools: list, messages: list) -> SimpleNamespace:
        resp = self.client.chat.completions.create(
            model=model,
            messages=to_openai_messages(system, messages),
            tools=[{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                                      "parameters": t["input_schema"]}} for t in tools],
            **{self.max_tokens_param: max_tokens},
        )
        return from_openai_response(resp)
