from pathlib import Path

from sentinel.cli import main

ROOT = Path(__file__).resolve().parent.parent


def test_demo_runs_offline_and_the_citation_check_bites(capsys):
    report = main([str(ROOT / "fixtures" / "inc-001"), "--stub", str(ROOT / "demo" / "inc-001.json")])
    assert report["status"] == "done" and report["change_id"] == "c-4e1a9b2"
    assert report["turns"] == 4          # turn 3's bad citation (L99999) was rejected, then fixed
    assert "L99999" not in report["evidence"]
