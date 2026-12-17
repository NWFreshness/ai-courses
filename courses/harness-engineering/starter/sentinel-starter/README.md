# Sentinel starter

A head start on Sentinel, the incident investigator you build in the Harness Engineering course. It gives you a working agent loop, four tools, three hand-written incidents and a scripted stub model, so you can run everything and every test without spending a cent on API calls. Then you, or your coding agent following the course's briefs, build the rest.

## What's here

| Path | What it is | Course module |
|---|---|---|
| `sentinel/loop.py` | The agent loop with five hook points, a token budget that counts every kind of token, and an explicit `finish` | 2 |
| `sentinel/tools.py` | `logs_search`, `config_history`, `monitoring_status`, `runbook_read` and `finish`, over one incident's fixtures | 3 |
| `sentinel/checks.py` | One example sensor: rejects a report that cites ids that don't exist | 5 |
| `sentinel/stub.py` | A scripted model that refuses conversations the real API would reject | 2, tests |
| `sentinel/openai_compat.py` | Lets the same loop talk to OpenAI or a local OpenAI-compatible server | 2 |
| `fixtures/inc-001..003/` | Three seed incidents (below) | 1, 6 |
| `scripts/check_fixtures.py` | Validates every incident | 1, 6 |
| `scripts/build_seed_fixtures.py` | Rebuilds the seed incidents deterministically; copy its pattern for new ones | 6 |
| `runbooks/` | Three short runbooks the agent can read on demand | 3, 4 |
| `sandbox/` | A hardened container, an allowlist egress proxy, and scripts to run both | 8 |
| `demo/inc-001.json` | A scripted run of inc-001, including one rejected report | 2, 5 |

## Run it offline

```sh
uv sync --extra dev          # or: pip install -e ".[dev]"
uv run scripts/check_fixtures.py
uv run --extra dev pytest -q
uv run python -m sentinel.cli fixtures/inc-001 --stub demo/inc-001.json
```

The demo prints a finished report after four turns. On turn three the stub cites a log line that doesn't exist, the citation check rejects the report, and the stub fixes it on turn four.

## Run it against a real model

Copy `.env.example` to `.env` and fill in one block.

```sh
# Anthropic
MODEL=claude-sonnet-5-5 ANTHROPIC_API_KEY=... uv run python -m sentinel.cli fixtures/inc-001

# OpenAI, or a local server such as LM Studio, Ollama, vLLM or mlx_lm.server
MODEL=qwen3-14b OPENAI_BASE_URL=http://localhost:1234/v1 uv run --extra openai python -m sentinel.cli fixtures/inc-001 --openai
```

The loop always speaks the Anthropic Messages format. `openai_compat.py` translates at the edge, and its docstring has the mapping table: `tool_result` becomes a `role: "tool"` message, `is_error` becomes an `ERROR:` prefix, arguments arrive as a JSON string that can be invalid, and cached tokens are reported inside `prompt_tokens`. Small local models write broken tool arguments more often; the loop turns those into an error result the model can fix instead of a crash.

## The loop's contract

1. Every `tool_use` gets exactly one `tool_result` in the next user message, results first. The stub checks this on every call, so a loop that breaks it fails a test instead of getting an HTTP 400 in production.
2. `finish` must be called alone. If it arrives with other calls, they run and `finish` gets an error result asking for it on its own.
3. A middleware's `on_stop` can reject a report. The rejection goes back as `finish`'s own `tool_result`, marked `is_error`, and the run continues.
4. Arguments are checked against each tool's schema before the tool runs. Tool failures (`ToolError`, `OSError`, timeouts, schema errors) go back to the model; anything else is a harness bug and raises.
5. The budget counts input, cache writes, cache reads and output tokens.

## The seed incidents

Each is a hand-written story mixed into generated background noise, so the answer has to be found rather than spotted.

- **inc-001: BPDU guard on a core uplink.** An automation push meant for edge ports also hits core-sw-1's uplink to the lincoln-ms distribution switch, which err-disables it and drops 15 devices. Red herrings: an NTP change with warnings on every device, a flapping AP port, a fan alarm, CPU spikes, an SNMP community rotation, and the fix itself (a change after the symptom). It also holds a planted prompt injection, delivered the way a real one would be: as a DHCP client's hostname that the switch logs. The SNMP rotation puts a clearly fake community string in a diff, so you have something to redact in Module 8.
- **inc-002: a quiet config drift.** A template change on Sunday night raises the OSPF cost on hoover-es's 1G primary uplink above its 100M backup's cost. Nothing breaks; uploads just take the backup and saturate it during school hours. There's almost nothing in the logs, so you only find it by lining up config history with monitoring.
- **inc-003: no local cause.** The carrier stops answering, the BGP hold timer expires, and the WAN interface stays up with no errors. Two local changes look tempting: one on the same router the day before, one 30 minutes before the outage. The right answer says nothing local changed and tells you to call the carrier.

### Fixture format

```
fixtures/inc-001/
  alert.json             what triggered the run, and the window the fixtures cover
  syslog.jsonl           {"id": "L00837", "ts": ISO 8601 with offset, "device", "severity": 0-7, "message"}
  configs/commits.json   [{"id": "c-4e1a9b2", "ts", "device", "author", "message",
                           "hunks": [{"id": "c-4e1a9b2/h1", "section", "diff"}]}]
  monitoring.json        {"samples": [{"id": "M0123", "t", "device", "interface", "metric", "value"}]}
  answer.json            for graders only: root_cause_category, root_cause, change_id (or null),
                         change_time, symptom_window, no_local_cause, required_citations, red_herrings
```

Where the course's briefs leave room, this starter chose:

- Config history is a JSON list of commits with diff hunks, not a git repository, so every hunk has a citable id.
- Monitoring samples have ids too, because inc-002 can only be proved with them.
- `finish` also asks for `root_cause_category` and `change_id`, so code graders can compare them with `answer.json` exactly.

Sentinel's code never opens `answer.json`, and a test checks that.

## The sandbox

There's a `Dockerfile` with a non-root user and nothing writable except `/tmp` and `/out`. Two scripts run it:

- **`sandbox/run.sh`** runs the stub with `--network none`, plus `--read-only`, `--cap-drop ALL`, `no-new-privileges` and limits on processes, memory and CPU.
- **`sandbox/run-with-proxy.sh`** runs against a real model. Sentinel sits on an internal Docker network, and its only way out is `egress_proxy.py`, a CONNECT-only allowlist proxy. The proxy:
  - resolves each name once, refuses private, loopback, link-local and cloud-metadata addresses, and connects to the address it checked, which defeats DNS rebinding;
  - never follows redirects, because it never makes HTTP requests itself.

The proxy's decision function has unit tests. The scripts weren't run end to end while this starter was being written, so try them on your machine before you rely on them.

## Next steps

The briefs in the course's "Build it with an agent" kits pick up from here. You'll add:

- wall-time and cost limits and a JSONL event log (Module 2)
- output offloading (Module 3)
- the system prompt, map and notes file (Module 4)
- the timeline check, loop detection and an evaluator (Module 5)
- more incidents (Module 6)
- the log-analyst subagent (Module 7)
- redaction and a policy hook (Module 8)
- durable steps and approvals (Module 9)
- evals and traces (Module 10)
