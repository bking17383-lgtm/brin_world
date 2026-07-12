"""cluster=hovind_tighten · REAL · collapse quote→rule spam · distinct IF→THEN"""
from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def handle(event: dict) -> dict:
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    grow_py = home / "jane/crew/hovind_tighten.py"
    result: dict = {}
    try:
        spec = importlib.util.spec_from_file_location("hovind_tighten", grow_py)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader
        spec.loader.exec_module(mod)
        result = mod.tighten()
    except Exception as e:
        result = {"ok": False, "bl": f"FAIL · hovind_tighten · {e}"}

    proof = cluster / "PROOF.txt"
    body = (
        f"HOVIND_TIGHTEN · {_now()}\nKIND=REAL\n"
        f"{result.get('bl')}\n"
        f"before={result.get('before')} unique={result.get('unique')} slim={result.get('slim')}\n"
        f"freed_rows={result.get('freed_rows')}\n"
        "LAW: wisdom over volume · grow must not re-spam\n"
    )
    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · hovind_tighten\nupdated={_now()}\nKIND=REAL\n"
        "Collapse QUOTE_RULES spam · RULES_UNIQUE + RUNNABLE · archive fat.\n",
        encoding="utf-8",
    )
    # also refresh hovind_rory STATUS from project
    status = home / "drop_pile/brin_world/projects/hovind_rory/STATUS.txt"
    if status.is_file():
        (home / "drop_pile/brin_world/brin5/clusters/hovind_rory/PROOF.txt").write_text(
            status.read_text(encoding="utf-8"), encoding="utf-8"
        )
    return {
        "ok": bool(result.get("ok")),
        "cluster": "hovind_tighten",
        "stub": False,
        "proof": str(proof),
        "bl": result.get("bl") or f"PASS · hovind_tighten · {proof}",
        "event": event,
    }
