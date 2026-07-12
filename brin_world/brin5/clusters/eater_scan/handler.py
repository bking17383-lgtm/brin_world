"""cluster=eater_scan · REAL · Brin OCR eater.hitme.dev (photos + video)"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def handle(event: dict) -> dict:
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    script = home / "jane/crew/eater_scan.py"
    bl = ""
    try:
        out = subprocess.check_output(
            [sys.executable, str(script), "once", "60"],
            text=True,
            timeout=480,
            stderr=subprocess.STDOUT,
        )
        bl = out.strip().splitlines()[-1] if out.strip() else "scanned"
        # prefer full JSON last block feel
        if "{" in out:
            bl = out[out.rfind("{") :].strip()[:500]
    except Exception as e:
        bl = f"FAIL · eater_scan · {e}"

    body = (
        f"EATER SCAN · Brin · {_now()}\n"
        f"KIND=REAL\n"
        f"door=https://eater.hitme.dev/\n"
        f"job: OCR landed photos+videos · baseball beep raw>$2 when cardish\n"
        f"LAW: Jane lands · Brin scans · no Jane army exec\n"
        f"{bl}\n"
    )
    proof = cluster / "PROOF.txt"
    proof.write_text(body, encoding="utf-8")
    (cluster / "LAST_RUN.txt").write_text(body, encoding="utf-8")
    bus = home / "fleet/bus/jane/EATER_SCAN_LIVE.txt"
    bus.write_text(body, encoding="utf-8")
    return {
        "ok": not bl.startswith("FAIL"),
        "cluster": "eater_scan",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · eater_scan · {_now()}" if not bl.startswith("FAIL") else bl,
    }
