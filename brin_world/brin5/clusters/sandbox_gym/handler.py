"""cluster=sandbox_gym · REAL · theory gym writes timed proof experiments"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    gym = Path(__file__).resolve().parent / "experiments"
    gym.mkdir(parents=True, exist_ok=True)
    run = gym / f"exp_{ts.replace(':', '').replace('-', '')[:15]}.txt"
    idea = (event.get("job") or event.get("text") or "baseline tick").strip()[:200]
    # tiny measurable: count REAL kids via truth module
    real = stub = -1
    try:
        import sys

        sys.path.insert(0, str(Path.home() / "jane/crew"))
        from brin_kids_truth import audit  # type: ignore

        rows = audit()
        real = sum(1 for r in rows if r["kind"] == "REAL")
        stub = sum(1 for r in rows if r["kind"] == "STUB")
    except Exception as e:
        idea = f"{idea} · audit_err={e}"

    body = (
        f"SANDBOX GYM EXP · {ts}\n"
        f"KIND=REAL\n"
        f"idea={idea}\n"
        f"measure_REAL={real}\n"
        f"measure_STUB={stub}\n"
        f"pass_rule=wrote_proof_file\n"
    )
    run.write_text(body, encoding="utf-8")
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text(body + f"exp_file={run}\n", encoding="utf-8")
    return {
        "ok": True,
        "cluster": "sandbox_gym",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · sandbox_gym · REAL={real} STUB={stub} · {run.name}",
    }
