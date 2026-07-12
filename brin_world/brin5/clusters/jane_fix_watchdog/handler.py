"""cluster=jane_fix_watchdog · Brin owns Jane's shipped fixes · monitor"""
from __future__ import annotations

import importlib.util
from pathlib import Path


def handle(event: dict) -> dict:
    script = Path.home() / "jane/crew/brin_jane_fix_watchdog.py"
    spec = importlib.util.spec_from_file_location("brin_jane_fix_watchdog", script)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    report = mod.run_checks()
    mod.write_reports(report)
    return {
        "ok": report["ok"],
        "cluster": "jane_fix_watchdog",
        "theater": False,
        "overall": report["overall"],
        "fails": report["hard_fails"],
        "bl": report["bl"],
        "live": str(Path.home() / "drop_pile/brin_world/brin5/clusters/jane_fix_watchdog/WATCHDOG_LIVE.txt"),
    }
