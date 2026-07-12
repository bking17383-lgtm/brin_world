"""cluster=specialist_clusters · REAL · inventory REAL vs STUB kids to disk"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    sys.path.insert(0, str(Path.home() / "jane/crew"))
    from brin_kids_truth import audit, render  # type: ignore

    rows = audit()
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    real = [r["name"] for r in rows if r["kind"] == "REAL"]
    stub = [r["name"] for r in rows if r["kind"] == "STUB"]
    other = [r["name"] for r in rows if r["kind"] not in ("REAL", "STUB")]
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    text = render() if callable(render) else ""
    if not text:
        text = "\n".join(f"{r['kind']}\t{r['name']}" for r in rows)
    proof.write_text(
        f"SPECIALIST CLUSTERS · {ts}\nKIND=REAL\n"
        f"REAL={len(real)} {real}\nSTUB={len(stub)} {stub}\nOTHER={other}\n"
        f"----\n{text}\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "specialist_clusters",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · specialist_clusters · REAL={len(real)} STUB={len(stub)}",
    }
