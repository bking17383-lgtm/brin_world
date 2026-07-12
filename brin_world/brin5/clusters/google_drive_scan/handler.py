"""cluster=google_drive_scan · inventory Drive names · no secret print"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone

def handle(event: dict) -> dict:
    out = Path.home() / "drop_pile/brin_world/brin5/clusters/google_drive_scan/LAST_RUN.txt"
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    roots = []
    for p in (
        Path("/mnt/shared/GoogleDrive"),
        Path.home() / "GoogleDrive",
        Path.home() / "google-drive",
    ):
        sample = []
        if p.is_dir():
            try:
                sample = sorted(x.name for x in p.iterdir())[:30]
            except OSError:
                sample = ["<error>"]
        roots.append({"path": str(p), "exists": p.is_dir(), "sample": sample})
    body = (
        f"GOOGLE DRIVE SCAN · {now}\nroots={roots}\n"
        f"keys: use ~/.stan only · never print values\n"
        f"event={event}\n"
    )
    out.write_text(body, encoding="utf-8")
    (Path.home() / "drop_pile/brin_world/brin5/clusters/google_drive_scan/PROOF.txt").write_text(
        f"PROOF · google_drive_scan\nwritten={now}\nLAST_RUN.txt\n", encoding="utf-8"
    )
    return {"ok": True, "cluster": "google_drive_scan", "roots": roots, "proof": str(out)}
