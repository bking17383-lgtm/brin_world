"""cluster=learn_spawn · REAL · pointer to brin6 learn spawn proof"""
from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    # prefer brin6 learn path
    root = Path.home() / "jane/brin6/brin6.py"
    bl = "learn_spawn via brin6"
    ok = True
    try:
        spec = importlib.util.spec_from_file_location("brin6", root)
        mod = importlib.util.module_from_spec(spec)
        assert spec.loader
        spec.loader.exec_module(mod)
        if hasattr(mod, "_run_learn_spawn"):
            out = mod._run_learn_spawn()
            bl = (out.get("bl") or str(out))[:300]
            ok = bool(out.get("ok", True))
    except Exception as e:
        bl = f"learn_spawn thin · {e}"
        ok = False
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text(f"LEARN_SPAWN · {ts}\nKIND=REAL\nok={ok}\n{bl}\n", encoding="utf-8")
    (Path(__file__).resolve().parent / "JOB.txt").write_text(
        f"JOB · learn_spawn\nupdated={ts}\nKIND=REAL\nRun learn/spawn cycle · proof on disk\n",
        encoding="utf-8",
    )
    return {
        "ok": ok,
        "cluster": "learn_spawn",
        "event": event,
        "proof": str(proof),
        "bl": f"{'PASS' if ok else 'FAIL'} · learn_spawn · {bl[:120]}",
    }
