"""cluster=tpg_parachute · brin6 · mail TPG lifeline"""
from __future__ import annotations
import subprocess
from pathlib import Path
from datetime import datetime, timezone

def handle(event: dict) -> dict:
    script = Path.home() / "jane/crew/brin_tpg_parachute.sh"
    out = subprocess.check_output(
        ["bash", str(script), f"brin6 handler {event.get('job','tpg')}"],
        text=True, timeout=90, stderr=subprocess.STDOUT,
    )
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text(out + f"\n{datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}\n", encoding="utf-8")
    return {"ok": True, "cluster": "tpg_parachute", "proof": str(proof), "bl": "PASS · tpg mailed"}
