"""cluster=brian_deal · REAL · gather how-to deal with Brian → notes on disk (NOT pack)"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


SOURCES = (
    "fleet/bus/jane/NO_GROW_JANE.txt",
    "fleet/bus/jane/JANE_PACKS_ONLY.txt",
    "fleet/bus/jane/DEVIN_HANDOFF.txt",
    "drop_pile/transcript_lab/brin_sarah/LATEST/BRIN_CARRY.txt",
    "drop_pile/brin_world/brin5/clusters/brian_deal/JOB.txt",
)


def handle(event: dict) -> dict:
    home = Path.home()
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    chunks: list[str] = [f"BRIAN DEAL NOTES · {ts}", "KIND=REAL", "LAW: Jane packs · Brin notes/proof only", ""]
    for rel in SOURCES:
        p = home / rel
        chunks.append(f"===== {rel} =====")
        if p.is_file():
            chunks.append(p.read_text(encoding="utf-8", errors="replace")[:2500])
        else:
            chunks.append("(missing)")
        chunks.append("")
    chunks.append(
        "RULES (short):\n"
        "- gut → carry → new terminal (NOT pack — Jane packs)\n"
        "- busy signals · love · no clog Jane\n"
        "- short BOTTOM LINE when busy\n"
        "- NO_GROW_JANE · Brin grows · Jane packs\n"
    )
    notes = Path(__file__).resolve().parent / "BRIAN_DEAL_NOTES.txt"
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    text = "\n".join(chunks)
    notes.write_text(text, encoding="utf-8")
    # keep old filename as pointer so stale readers don't invent a pack ritual
    legacy = Path(__file__).resolve().parent / "BRIAN_DEAL_PACK.txt"
    legacy.write_text(
        f"RENAMED · {ts}\nSee BRIAN_DEAL_NOTES.txt\nLAW: Jane packs · this file is not a pack.\n",
        encoding="utf-8",
    )
    proof.write_text(
        f"brian_deal · {ts}\nKIND=REAL\nnotes={notes}\nbytes={len(text)}\n"
        f"LAW: Jane packs · Brin notes only\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "brian_deal",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · brian_deal · notes {notes.name} · not pack",
    }
