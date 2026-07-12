"""cluster=attic_track · REAL · SHOVE OCR inventory · ~6k · Part1 no insurance"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    project = home / "drop_pile/brin_world/projects/attic_track"
    project.mkdir(parents=True, exist_ok=True)
    shove = home / "jane/crew/shove.py"

    # ensure zones + rebuild items
    try:
        subprocess.check_output(
            [sys.executable, str(shove), "zones"],
            text=True,
            timeout=30,
            stderr=subprocess.STDOUT,
        )
    except Exception:
        pass
    bl_build = ""
    try:
        out = subprocess.check_output(
            [sys.executable, str(home / "jane/crew/inventory_ocr.py"), "build"],
            text=True,
            timeout=180,
            stderr=subprocess.STDOUT,
        )
        bl_build = [ln for ln in out.splitlines() if ln.startswith("BL:")][-1] if out.strip() else "built"
    except Exception as e:
        bl_build = f"FAIL build · {e}"

    items_n = 0
    items = project / "ITEMS.jsonl"
    if items.is_file():
        items_n = sum(1 for ln in items.open(encoding="utf-8", errors="replace") if ln.strip())

    proof_src = project / "OCR_INVENTORY_PROOF.txt"
    body = proof_src.read_text(encoding="utf-8") if proof_src.is_file() else ""
    body += (
        f"\nSHOVE cluster_run={ts}\n"
        f"items={items_n}\n{bl_build}\n"
        "PART1: inventory only · insurance Part2 ignored\n"
        "SCAN: https://grayskull.hitme.dev/scan.html\n"
        "CLI: shove once | bulk | build | count | search | decide | zones\n"
    )
    proof = cluster / "PROOF.txt"
    proof.write_text(body, encoding="utf-8")
    (project / "LAST.txt").write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · attic_track / SHOVE\nupdated={ts}\nKIND=REAL\n"
        "SHOVE OCR inventory · ~6k target · Part1 no insurance.\n",
        encoding="utf-8",
    )
    (cluster / "README.txt").write_text(
        "SHOVE · organize hoarders · OCR inventory\nKIND=REAL\nPart1 only · insurance later\n",
        encoding="utf-8",
    )
    try:
        (home / "fleet/bus/jane/SHOVE_PROOF.txt").write_text(body, encoding="utf-8")
    except OSError:
        pass
    ok = "FAIL" not in bl_build
    return {
        "ok": ok,
        "cluster": "attic_track",
        "event": event,
        "proof": str(proof),
        "items": items_n,
        "bl": f"{'PASS' if ok else 'FAIL'} · SHOVE · items={items_n} · {bl_build[:100]}",
    }
