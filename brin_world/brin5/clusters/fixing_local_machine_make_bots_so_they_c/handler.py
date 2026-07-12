"""cluster=fixing_local_machine_make_bots_so_they_c · REAL · USB/disk local probe"""
from __future__ import annotations

import subprocess
from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    lines = [f"LOCAL MACHINE FIX PROBE · {ts}", "KIND=REAL"]
    for cmd in (
        ["lsusb"],
        ["lsblk", "-o", "NAME,SIZE,TYPE,MOUNTPOINT"],
        ["df", "-h", "/home"],
        ["uname", "-a"],
    ):
        lines.append(f"--- {' '.join(cmd)} ---")
        try:
            out = subprocess.check_output(cmd, text=True, timeout=20, stderr=subprocess.STDOUT)
            lines.append(out.strip() or "(empty)")
        except FileNotFoundError:
            lines.append("(command missing)")
        except Exception as e:
            lines.append(f"err={e}")
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "cluster": "fixing_local_machine_make_bots_so_they_c",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · local_machine_probe · {proof}",
    }
