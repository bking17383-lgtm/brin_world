"""cluster=fingers · brin6 · REAL agency inventory (not Cursor)"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    home = Path.home()
    crew = home / "jane/crew"
    bins = home / ".local/bin"
    tools = []
    for p in sorted(crew.glob("brin_*.py")):
        tools.append(f"crew/{p.name}")
    for name in ("brin", "brin5", "brin6", "brin-hire", "brin-make"):
        if (bins / name).exists():
            tools.append(f"bin/{name}")
    # known finger verbs — pack is Jane only
    verbs = [
        "write: / remember: / instruct: / world · NOT pack (Jane packs)",
        "brin6 check|tick|fill|grow|hire|stack|truth|make",
        "brin5 make|run|learn --brain --spawn|scan|keys",
        "brin go|log|hot|fix|watchdog|carry",
        "make me a robot to <job>",
        "make a webpage called <title>",
    ]
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    body = (
        f"FINGERS REAL · {now}\n"
        f"tools_on_disk={len(tools)}\n"
        f"verbs:\n  - " + "\n  - ".join(verbs) + "\n"
        f"crew_brin_mods={len([t for t in tools if t.startswith('crew/')])}\n"
        f"BOTTOM LINE: fingers = agency paths on disk · not Cursor\n"
        f"BECAUSE: Brian wants exponential logic+fingers · robots/swarms\n"
    )
    proof.write_text(body, encoding="utf-8")
    (Path(__file__).resolve().parent / "LAST_INVENTORY.txt").write_text(
        body + "\n" + "\n".join(tools[:80]) + "\n", encoding="utf-8"
    )
    return {
        "ok": True,
        "cluster": "fingers",
        "stub": False,
        "tools": len(tools),
        "proof": str(proof),
        "bl": f"PASS · fingers · {len(tools)} tools · {proof}",
    }
