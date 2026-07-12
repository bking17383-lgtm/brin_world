"""cluster=baseball_teach · REAL · today IDs → skinny teach law (no OCR flood)"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def handle(event: dict) -> dict:
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    project = home / "drop_pile/brin_world/projects/baseball_teach"
    project.mkdir(parents=True, exist_ok=True)
    src = home / "drop_pile/ocr_backend/IDENTIFY_TODAY.json"
    human = home / "drop_pile/ocr_backend/IDENTIFY_HUMAN.json"

    rows = []
    if src.is_file():
        try:
            d = json.loads(src.read_text(encoding="utf-8"))
            rows = d.get("kept") or d.get("rows") or []
        except json.JSONDecodeError:
            rows = []
    if not rows and human.is_file():
        try:
            d = json.loads(human.read_text(encoding="utf-8"))
            rows = [r for r in (d.get("rows") or []) if r.get("tag") in ("BW_LARGE", "CARD", "PILE")]
        except json.JSONDecodeError:
            rows = []

    lines = [
        f"BASEBALL TEACH · today window · {_now()}",
        "LAW: 12h stills only · large B&W first · no keep/up_ junk mix",
        f"n={len(rows)}",
        "",
        "## Runnable",
        "- IF chroma-BW up_ from prior day → NOT card · park not_cards",
        "- IF jersey GRAIG #9 → Graig Nettles",
        "- IF Dodgers #19 signed Jim/James Gilliam → Jim Gilliam",
        "- IF Reggie Jackson ink on BW plate shot → Reggie signed 8x10",
        "- IF Garvey #6 stretch 395 → Steve Garvey",
        "- IF Ken McMullen ink To Dave → Ken McMullen promo",
        "- IF Braves #44 BW swing → LIKELY Hank Aaron",
        "- IF 1971 Topps black border ATHLETICS vida blue → Vida Blue",
        "- IF pile Don Sutton black border → name once · don't CollX×year spam",
        "",
        "## Today IDs",
    ]
    for r in rows:
        lines.append(f"· {r.get('id','?')} [{r.get('tag')}] {r.get('id_best','')[:100]}")
        lines.append(f"    {r.get('file','')}")

    body = "\n".join(lines) + "\n"
    (project / "TEACH.txt").write_text(body, encoding="utf-8")
    proof = cluster / "PROOF.txt"
    proof.write_text(body, encoding="utf-8")
    try:
        (home / "fleet/bus/jane/BASEBALL_TEACH.txt").write_text(body[:5000], encoding="utf-8")
    except OSError:
        pass
    (cluster / "JOB.txt").write_text(
        f"JOB · baseball_teach\nupdated={_now()}\nKIND=REAL\n"
        "Today identify set → teach law · no OCR grind · no old mix.\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "baseball_teach",
        "stub": False,
        "n": len(rows),
        "proof": str(proof),
        "bl": f"PASS · baseball_teach · n={len(rows)} · {proof}",
        "event": event,
    }
