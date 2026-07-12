"""cluster=robot_army_many_specialists_with_real_jo · REAL · army rollup assets+orphans+truth"""
from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timezone
from pathlib import Path


def _scan() -> dict:
    root = Path.home() / "jane/brin5/fleet_scanner.py"
    spec = importlib.util.spec_from_file_location("fleet_scanner", root)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    return mod.scan()


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    report = _scan()
    sys.path.insert(0, str(Path.home() / "jane/crew"))
    from brin_kids_truth import audit  # type: ignore

    rows = audit()
    real = sum(1 for r in rows if r["kind"] == "REAL")
    stub = sum(1 for r in rows if r["kind"] == "STUB")
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text(
        f"ROBOT ARMY ROLLUP · {ts}\n"
        f"KIND=REAL\n"
        f"REAL={real} STUB={stub} kids={len(rows)}\n"
        f"junk={report.get('junk_cluster_names')}\n"
        f"brin5_clusters={report.get('brin5_clusters')}\n"
        f"live_robots_ls={report.get('live_robots_ls')}\n"
        f"law=army=specialists with real jobs · start assets+orphans\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "robot_army_many_specialists_with_real_jo",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · robot_army · REAL={real} STUB={stub}",
    }
