"""cluster=memorabilia · REAL · catalog memorabilia-ish paths on disk"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


SEARCH_ROOTS = (
    "drop_pile",
    "fleet/bus/jane",
    "Pictures",
    "Documents",
)
KEYWORDS = ("memorabilia", "card", "cards", "collection", "collect", "keepsake", "album")


def handle(event: dict) -> dict:
    home = Path.home()
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    hits: list[str] = []
    for root_name in SEARCH_ROOTS:
        root = home / root_name
        if not root.is_dir():
            continue
        try:
            for p in root.rglob("*"):
                if len(hits) >= 80:
                    break
                name = p.name.lower()
                if any(k in name for k in KEYWORDS):
                    hits.append(str(p.relative_to(home)) if str(p).startswith(str(home)) else str(p))
        except (PermissionError, OSError):
            continue
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    catalog = Path(__file__).resolve().parent / "CATALOG.txt"
    body = (
        f"MEMORABILIA CATALOG · {ts}\nKIND=REAL\nhits={len(hits)}\n"
        + "\n".join(hits[:80])
        + ("\n" if hits else "(no path-name hits yet — drop files with card/collection in name)\n")
    )
    catalog.write_text(body, encoding="utf-8")
    proof.write_text(body, encoding="utf-8")
    return {
        "ok": True,
        "cluster": "memorabilia",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · memorabilia · hits={len(hits)}",
    }
