import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("MODEL", "stub")
os.environ.setdefault("SENTINEL_RUNBOOKS", str(ROOT / "runbooks"))
os.environ.setdefault("SENTINEL_INCIDENT", str(ROOT / "fixtures" / "inc-001"))
sys.path.insert(0, str(ROOT))
