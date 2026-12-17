import importlib.util
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_fixtures", ROOT / "scripts" / "check_fixtures.py")
cf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cf)


def test_seed_incidents_are_valid():
    for name in ("inc-001", "inc-002", "inc-003"):
        assert cf.check_incident(ROOT / "fixtures" / name) == []


def broken(tmp_path, name, edit):
    d = tmp_path / name
    shutil.copytree(ROOT / "fixtures" / name, d)
    answer = json.loads((d / "answer.json").read_text())
    edit(answer)
    (d / "answer.json").write_text(json.dumps(answer))
    return cf.check_incident(d)


def test_catches_a_missing_citation(tmp_path):
    problems = broken(tmp_path, "inc-001", lambda a: a["required_citations"].append("L99999"))
    assert any("L99999" in p for p in problems)


def test_catches_a_change_after_the_symptom(tmp_path):
    def edit(a):
        a["change_id"], a["change_time"] = "c-a03f5d6", "2026-11-03T10:12:58-08:00"
    assert any("precede" in p for p in broken(tmp_path, "inc-001", edit))


def test_no_local_cause_means_no_change(tmp_path):
    problems = broken(tmp_path, "inc-003", lambda a: a.update(change_id="c-77ab301"))
    assert any("no_local_cause" in p for p in problems)
