"""The loop's contract with the API and with the model, tested offline with the stub."""
import pytest

from sentinel.loop import FINISH_ALONE, NUDGE_END, NUDGE_MAX_TOKENS, Decision, Middleware, agent, tokens_used
from sentinel.stub import ProtocolError, StubClient, check_protocol
from sentinel.tools import FINISH_SCHEMA, Tool, ToolError

REPORT = {"root_cause": "A test root cause that is long enough.", "root_cause_category": "config_change",
          "change_id": "c-0000001", "timeline": [{"time": "2026-11-03T09:40:12-08:00", "event": "x"}],
          "evidence": ["L00001"], "confidence": "high"}


def boom(**_):
    raise ZeroDivisionError("harness bug")


def oops(**_):
    raise ToolError("No device named x. Known devices: a, b.")


TOOLS = [Tool("echo", "Echo text.", {"type": "object", "properties": {"text": {"type": "string"}},
                                     "required": ["text"], "additionalProperties": False},
              lambda text: f"echo: {text}"),
         Tool("boom", "Raises.", {"type": "object"}, boom),
         Tool("oops", "Fails the model's way.", {"type": "object"}, oops),
         Tool("finish", "Finish.", FINISH_SCHEMA)]


def use(i, name, args):
    return {"type": "tool_use", "id": i, "name": name, "input": args}


def results(client, request_index):
    """The tool_result blocks the loop sent in a given request's last message."""
    return client.requests[request_index]["messages"][-1]["content"]


def run(script, **kw):
    client = StubClient(script)
    return agent("Investigate.", tools=TOOLS, client=client, **kw), client


def test_finish_alone_ends_the_run():
    out, client = run([{"content": [use("f1", "finish", REPORT)]}])
    assert out["status"] == "done" and out["root_cause_category"] == "config_change" and out["turns"] == 1
    check_protocol(out["messages"])               # the transcript is still valid to continue


def test_finish_with_siblings_runs_them_and_rejects_finish():
    out, client = run([{"content": [use("e1", "echo", {"text": "hi"}), use("f1", "finish", REPORT)]},
                       {"content": [use("f2", "finish", REPORT)]}])
    sent = results(client, 1)
    assert [b["tool_use_id"] for b in sent] == ["e1", "f1"]
    assert sent[0]["content"] == "echo: hi" and not sent[0]["is_error"]
    assert sent[1]["content"] == FINISH_ALONE and sent[1]["is_error"]
    assert out["status"] == "done" and out["turns"] == 2


class RejectOnce(Middleware):
    def __init__(self): self.calls = 0
    def on_stop(self, messages):
        self.calls += 1
        return "make check failed: 2 tests" if self.calls == 1 else None


def test_on_stop_rejection_goes_back_as_finishs_own_result():
    # The stub is strict: if the rejection were sent as plain text without a tool_result
    # for f1, the second request would raise ProtocolError, as the real API returns 400.
    out, client = run([{"content": [use("f1", "finish", REPORT)]},
                       {"content": [use("f2", "finish", REPORT)]}], middleware=[RejectOnce()])
    sent = results(client, 1)
    assert sent == [{"type": "tool_result", "tool_use_id": "f1", "content": "make check failed: 2 tests",
                     "is_error": True}]
    assert out["status"] == "done" and out["turns"] == 2


def test_the_old_bug_is_caught_offline():
    bad = [{"role": "user", "content": "go"},
           {"role": "assistant", "content": [use("f1", "finish", REPORT)]},
           {"role": "user", "content": "Not done: tests fail."}]
    with pytest.raises(ProtocolError):
        check_protocol(bad)


def test_invalid_arguments_come_back_as_an_error_naming_the_problem():
    out, client = run([{"content": [use("e1", "echo", {"text": 5})]},
                       {"content": [use("e2", "echo", "not an object")]},
                       {"content": [use("f1", "finish", {**REPORT, "evidence": []})]},
                       {"content": [use("f2", "finish", REPORT)]}])
    first, second, third = results(client, 1)[0], results(client, 2)[0], results(client, 3)[0]
    assert first["is_error"] and "text" in first["content"] and "not of type 'string'" in first["content"]
    assert second["is_error"] and "JSON object" in second["content"]
    assert third["is_error"] and "evidence" in third["content"]
    assert out["status"] == "done"


def test_tool_errors_go_to_the_model_but_harness_bugs_raise():
    out, client = run([{"content": [use("o1", "oops", {})]}, {"content": [use("f1", "finish", REPORT)]}])
    sent = results(client, 1)[0]
    assert sent["is_error"] and sent["content"].startswith("ToolError: No device named x")
    with pytest.raises(ZeroDivisionError):
        run([{"content": [use("b1", "boom", {})]}])


def test_unknown_tool_and_policy_block_are_errors():
    class NoEcho(Middleware):
        def before_tool(self, name, args):
            return Decision(False, "echo is disabled in this run") if name == "echo" else Decision()
    out, client = run([{"content": [use("u1", "nope", {}), use("e1", "echo", {"text": "x"})]},
                       {"content": [use("f1", "finish", REPORT)]}], middleware=[NoEcho()])
    unknown, blocked = results(client, 1)
    assert unknown["is_error"] and "Available tools: echo" in unknown["content"]
    assert blocked["is_error"] and blocked["content"] == "Blocked by policy: echo is disabled in this run"


def test_budget_counts_every_kind_of_token():
    usage = {"input_tokens": 100, "cache_creation_input_tokens": 200, "cache_read_input_tokens": 300,
             "output_tokens": 50}
    from types import SimpleNamespace
    assert tokens_used(SimpleNamespace(**usage)) == 650
    out, _ = run([{"content": [use("e1", "echo", {"text": "a"})], "usage": usage},
                  {"content": [use("e2", "echo", {"text": "b"})], "usage": usage}],
                 max_tokens_total=1000)
    assert out["status"] == "budget_exceeded" and out["tokens"] == 1300 and out["turns"] == 2


def test_nudges_and_turn_limit():
    out, client = run([{"content": [{"type": "text", "text": "I think it's done."}], "stop_reason": "end_turn"},
                       {"content": [{"type": "text", "text": "long..."}], "stop_reason": "max_tokens"},
                       {"content": [use("e1", "echo", {"text": "x"})]}], max_turns=3)
    assert client.requests[1]["messages"][-1]["content"] == NUDGE_END
    assert client.requests[2]["messages"][-1]["content"] == NUDGE_MAX_TOKENS
    assert out["status"] == "turn_limit"
