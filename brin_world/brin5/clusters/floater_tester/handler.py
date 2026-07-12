"""cluster=floater_tester · REAL · smoke-test float lane writes proof"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text(
        f"FLOATER TESTER · {ts}\nKIND=REAL\nok=True\nevent_keys={list(event.keys())}\n",
        encoding="utf-8",
    )
    (Path(__file__).resolve().parent / "JOB.txt").write_text(
        f"JOB · floater_tester\nupdated={ts}\nKIND=REAL\nSmoke float lane · write proof each tick\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "floater_tester",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · floater_tester · {ts}",
    }
