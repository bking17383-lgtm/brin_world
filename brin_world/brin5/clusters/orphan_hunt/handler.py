"""cluster=orphan_hunt · brin5 · real scan via fleet_scanner"""
from __future__ import annotations

from pathlib import Path
import importlib.util


def handle(event: dict) -> dict:
    root = Path.home() / "jane/brin5/fleet_scanner.py"
    spec = importlib.util.spec_from_file_location("fleet_scanner", root)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    report = mod.scan()
    proof = Path(__file__).resolve().parent / "LAST_SCAN.txt"
    junk = report.get("junk_cluster_names")
    live = report.get("live_robots_ls")
    proof.write_text(
        f"ORPHAN SCAN · via fleet_scanner\n"
        f"junk={junk}\n"
        f"live_robots_ls={live}\n"
        f"see also assets_inventory/LAST_SCAN.txt\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "orphan_hunt",
        "event": event,
        "proof": str(proof),
        "junk": junk,
        "bl": f"PASS · orphan_hunt · junk={junk}",
    }
