"""cluster=hovind_rory · REAL · digest teach into growing CONTEXT WINDOW

Brian: 95% rail was stale (files on disk ≠ teach done).
Honest % comes from hovind_context_grow · quote→rules + digested bytes.
"""
from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def handle(event: dict) -> dict:
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    project = home / "drop_pile/brin_world/projects/hovind_rory"
    project.mkdir(parents=True, exist_ok=True)
    for sub in ("corpus", "transcripts", "index", "notes", "context"):
        (cluster / sub).mkdir(parents=True, exist_ok=True)
        (project / sub).mkdir(parents=True, exist_ok=True)

    # Grow context window + digest cursor (the real teach work)
    grow_py = home / "jane/crew/hovind_context_grow.py"
    grow_result: dict = {}
    if grow_py.is_file():
        try:
            spec = importlib.util.spec_from_file_location("hovind_context_grow", grow_py)
            mod = importlib.util.module_from_spec(spec)
            assert spec.loader
            spec.loader.exec_module(mod)
            # each army tick: several digest passes + expand window
            grow_result = mod.grow(passes=6, expand_window=True)
        except Exception as e:
            grow_result = {"ok": False, "bl": f"FAIL · context_grow · {e}", "teach_pct": 0}

    teach_pct = int(grow_result.get("teach_pct") or 0)
    phase = grow_result.get("phase") or "TEACH_DIGESTING"
    active = project / "context" / "CONTEXT_ACTIVE.txt"
    ledger = project / "context" / "CONTEXT_LEDGER.json"

    # mirror status already written by grower; refresh cluster proof
    status_path = project / "STATUS.txt"
    status = status_path.read_text(encoding="utf-8") if status_path.is_file() else (
        f"HOVIND/RORY · {_now()}\nSTATUS: {phase} · {teach_pct}%\n"
    )
    (cluster / "STATUS.txt").write_text(status, encoding="utf-8")
    proof = cluster / "PROOF.txt"
    proof.write_text(status, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · hovind_rory\nupdated={_now()}\nKIND=REAL\n"
        "Digest teach into CONTEXT_ACTIVE · grow window · quote→rules. Important.\n",
        encoding="utf-8",
    )
    # stop writing empty GROW_ spam as "progress"
    tick = project / "notes" / f"DIGEST_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    tick.write_text(
        f"DIGEST TICK · {_now()}\n"
        f"event={event}\n"
        f"grow={grow_result.get('bl')}\n"
        f"teach_pct={teach_pct}\n"
        f"active={active}\n"
        f"ledger={ledger}\n",
        encoding="utf-8",
    )

    return {
        "ok": bool(grow_result.get("ok", True)),
        "cluster": "hovind_rory",
        "stub": False,
        "pct": teach_pct,
        "proof": str(proof),
        "bl": grow_result.get("bl")
        or f"PASS · hovind_rory · teach={teach_pct}% · {proof}",
    }
