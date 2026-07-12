"""cluster=ocr_backend · REAL · multi-engine OCR backend · Jane lite"""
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
    script = home / "jane/crew/ocr_backend.py"
    bl = ""
    try:
        out = subprocess.check_output(
            [sys.executable, str(script), "watch", "6"],
            text=True,
            timeout=900,
            stderr=subprocess.STDOUT,
        )
        bl = out.strip().splitlines()[-1] if out.strip() else "ok"
        if "{" in out:
            bl = out[out.rfind("{") :].strip()[:600]
    except Exception as e:
        bl = f"FAIL · ocr_backend · {e}"

    body = (
        f"OCR BACKEND · Brin · {_now()}\n"
        f"KIND=REAL\n"
        f"LAW: Jane lite · bots run OCR · engines vote\n"
        f"{bl}\n"
    )
    (cluster / "PROOF.txt").write_text(body, encoding="utf-8")
    (cluster / "LAST_RUN.txt").write_text(body, encoding="utf-8")
    bus = home / "fleet/bus/jane/OCR_BACKEND_LIVE.txt"
    bus.parent.mkdir(parents=True, exist_ok=True)
    bus.write_text(body, encoding="utf-8")
    ok = not str(bl).startswith("FAIL")
    return {
        "ok": ok,
        "cluster": "ocr_backend",
        "event": event,
        "proof": str(cluster / "PROOF.txt"),
        "bl": f"PASS · ocr_backend · {_now()}" if ok else bl,
    }
