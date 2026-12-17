import json
from types import SimpleNamespace as NS

from sentinel.loop import agent
from sentinel.openai_compat import OpenAICompatClient, from_openai_response, to_openai_messages
from tests.test_loop import REPORT, TOOLS


def completion(content=None, calls=(), finish="tool_calls", prompt=1000, cached=600, completion_tokens=50):
    tool_calls = [NS(id=i, type="function", function=NS(name=n, arguments=a)) for i, n, a in calls] or None
    return NS(choices=[NS(message=NS(content=content, tool_calls=tool_calls), finish_reason=finish)],
              usage=NS(prompt_tokens=prompt, completion_tokens=completion_tokens,
                       prompt_tokens_details=NS(cached_tokens=cached)))


class FakeOpenAI:
    def __init__(self, responses):
        self.responses, self.requests = list(responses), []
        self.chat = NS(completions=NS(create=self.create))

    def create(self, **kw):
        self.requests.append(json.loads(json.dumps(kw)))       # snapshot, and prove it's JSON-serializable
        return self.responses.pop(0)


def test_request_translation():
    msgs = [{"role": "user", "content": "Investigate."},
            {"role": "assistant", "content": [NS(type="text", text="Looking."),
                                              NS(type="tool_use", id="call_1", name="echo", input={"text": "a"})]},
            {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "call_1", "content": "boom",
                                          "is_error": True}]}]
    out = to_openai_messages("You are Sentinel.", msgs)
    assert out[0] == {"role": "system", "content": "You are Sentinel."}
    assert out[2]["tool_calls"][0] == {"id": "call_1", "type": "function",
                                       "function": {"name": "echo", "arguments": '{"text": "a"}'}}
    assert out[3] == {"role": "tool", "tool_call_id": "call_1", "content": "ERROR: boom"}


def test_response_translation_and_usage():
    r = from_openai_response(completion(calls=[("call_9", "echo", '{"text": "x"}')]))
    assert r.stop_reason == "tool_use" and r.content[0].input == {"text": "x"}
    assert (r.usage.input_tokens, r.usage.cache_read_input_tokens, r.usage.output_tokens) == (400, 600, 50)
    assert from_openai_response(completion(content="hi", finish="length")).stop_reason == "max_tokens"


def test_invalid_json_arguments_become_an_error_result_and_the_run_continues():
    fake = FakeOpenAI([completion(calls=[("call_1", "echo", '{"text": "unterminated')]),
                       completion(calls=[("call_2", "finish", json.dumps(REPORT))])])
    out = agent("Investigate.", tools=TOOLS, client=OpenAICompatClient(fake))
    tool_msg = fake.requests[1]["messages"][-1]
    assert tool_msg["role"] == "tool" and tool_msg["tool_call_id"] == "call_1"
    assert tool_msg["content"].startswith("ERROR: Arguments for echo must be a JSON object")
    assert fake.requests[1]["tools"][0]["type"] == "function"
    assert out["status"] == "done"


def test_local_server_without_usage_details():
    c = completion(content="ok", finish="stop")
    c.usage.prompt_tokens_details = None
    assert from_openai_response(c).usage.cache_read_input_tokens == 0
