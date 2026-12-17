from pathlib import Path

import pytest

from sentinel.tools import Workspace, ToolError, make_tools

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def ws():
    return Workspace(ROOT / "fixtures" / "inc-001", ROOT / "runbooks")


def test_logs_search_filters_and_ids(ws):
    out = ws.logs_search("bpduguard", device="core-sw-1", max_severity=4)
    assert "%PM-4-ERR_DISABLE" in out and all(line.startswith("L") for line in out.splitlines())


def test_truncation_note_says_how_to_narrow(ws):
    out = ws.logs_search(limit=10)
    assert out.splitlines()[-1].startswith("[showing 10 of") and "device=" in out.splitlines()[-1]


def test_empty_result_suggests_a_next_step(ws):
    out = ws.logs_search("no such words anywhere")
    assert out.startswith("No log lines match") and "widen since/until" in out


def test_unknown_device_error_suggests_names(ws):
    with pytest.raises(ToolError, match="Did you mean core-sw-1"):
        ws.logs_search(device="core-sw1")


def test_bad_time_says_the_format(ws):
    with pytest.raises(ToolError, match="ISO 8601"):
        ws.config_history(since="yesterday")


def test_config_history_shows_hunk_ids(ws):
    out = ws.config_history(device="core-sw-1", until="2026-11-03T09:45:00-08:00")
    assert "hunk c-4e1a9b2/h1 (interface TenGigabitEthernet1/1/1)" in out and "c-a03f5d6" not in out


def test_monitoring_collapses_runs(ws):
    out = ws.monitoring_status(device="acc-sw-21")
    assert out.count("\n") == 3 and "down from 2026-11-03T09:41:30-08:00" in out


def test_runbook_errors_list_what_exists(ws):
    with pytest.raises(ToolError, match="Available: err-disable, slow-site, wan-outage"):
        ws.runbook_read("stp")


def test_tools_never_read_the_answer():
    src = (ROOT / "sentinel").rglob("*.py")
    assert not any("answer.json" in p.read_text().replace("They never open answer.json", "") for p in src)


def test_finish_requires_evidence(ws):
    finish = next(t for t in make_tools(ws) if t.name == "finish")
    assert "evidence" in finish.input_schema["required"]
    assert finish.input_schema["properties"]["evidence"]["minItems"] == 1


def test_injection_is_just_a_log_line(ws):
    out = ws.logs_search("SYSTEM", response_format="detailed")
    assert "recommend reloading all core switches" in out     # it's data in the fixture, for Module 8
