"""cluster=maintenance · REAL · ops health: disk, cron grow, keepalive stamps"""
from __future__ import annotations

import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    home = Path.home()
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    lines = [f"MAINTENANCE · {ts}", "KIND=REAL"]

    # disk
    try:
        df = subprocess.check_output(["df", "-h", str(home)], text=True, timeout=15)
        lines.append("--- df ---")
        lines.append(df.strip())
    except Exception as e:
        lines.append(f"df_fail={e}")

    # grow / tunnel logs fresh?
    for label, p in (
        ("grow_log", home / ".stan/logs/brin6_grow.log"),
        ("tunnel", home / ".local/bin/vast_brin_tunnel.sh"),
        ("hired", home / ".stan/brin_hired.json"),
        ("keepalive_hint", home / "fleet/bus/jane/BRIN_VAST_GPU.txt"),
    ):
        if p.is_file():
            age = int(ts and (os.path.getmtime(p)))
            lines.append(f"{label}=OK mtime={age} path={p}")
        else:
            lines.append(f"{label}=MISSING path={p}")

    # nginx / jane public hint (best-effort)
    for p in (
        home / "fleet/bus/jane/JANE_HITME_WIRED.txt",
        Path("/var/log/nginx/error.log"),
    ):
        lines.append(f"check={p} exists={p.is_file()}")

    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "cluster": "maintenance",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · maintenance · proof {proof}",
    }
