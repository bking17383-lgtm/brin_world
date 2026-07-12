"""cluster=scan_orphans_on_disk · REAL · disk orphan scan via fleet_scanner"""
from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    root = Path.home() / "jane/brin5/fleet_scanner.py"
    spec = importlib.util.spec_from_file_location("fleet_scanner", root)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    report = mod.scan()
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    junk = report.get("junk_cluster_names")
    live = report.get("live_robots_ls")
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    proof.write_text(
        f"SCAN ORPHANS ON DISK · {ts}\n"
        f"KIND=REAL\n"
        f"junk={junk}\n"
        f"live_robots_ls={live}\n"
        f"engine=fleet_scanner\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "scan_orphans_on_disk",
        "event": event,
        "proof": str(proof),
        "junk": junk,
        "bl": f"PASS · scan_orphans_on_disk · junk={junk}",
    }
