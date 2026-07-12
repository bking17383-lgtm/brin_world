"""cluster=cbox_watch · REAL · watch convert_inbox cbox videos · Jane too busy for phones"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

INBOXES = (
    Path("/mnt/shared/GoogleDrive/MyDrive/convert_inbox"),
    Path.home() / "GoogleDrive/MyDrive/convert_inbox",
    Path.home() / "drop_pile/convert_inbox",
)


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _inbox() -> Path | None:
    for p in INBOXES:
        if p.is_dir():
            return p
    return None


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    proof = cluster / "PROOF.txt"
    bus = home / "fleet/bus/jane/CBOX_WATCH_LATEST.txt"
    state = home / ".stan" / "cbox_watch_state.json"

    root = _inbox()
    lines = [
        f"CBOX WATCH · {ts}",
        "KIND=REAL",
        "law: Brin watches cbox/email · Jane too busy to answer phones",
        f"inbox={root or 'MISSING'}",
    ]
    newish = []
    newest = None
    if root:
        vids = sorted(
            [p for p in root.glob("*cbox*.mp4") if p.is_file()],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        lines.append(f"cbox_videos_total={len(vids)}")
        prev = {}
        if state.is_file():
            try:
                prev = json.loads(state.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                prev = {}
        seen = set(prev.get("seen") or [])
        for p in vids[:20]:
            row = {
                "name": p.name,
                "bytes": p.stat().st_size,
                "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
            }
            if newest is None:
                newest = row
            if p.name not in seen:
                newish.append(row)
        # update seen (cap)
        for p in vids:
            seen.add(p.name)
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(
            json.dumps(
                {
                    "ts": ts,
                    "newest": newest,
                    "new_count": len(newish),
                    "seen": sorted(seen)[-200:],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        lines.append(f"new_since_last={len(newish)}")
        if newest:
            lines.append(f"newest={newest['name']} · {newest['bytes']}b · {newest['mtime']}")
        if newish:
            lines.append("NEW:")
            for r in newish[:10]:
                lines.append(f"  · {r['name']} · {r['bytes']}b · {r['mtime']}")
            lines.append("ALERT: new cbox — team may have video brief · crew read bus")
        else:
            lines.append("BOTTOM LINE: watching · no new cbox since last tick")
    else:
        lines.append("FAIL · convert_inbox missing")

    lines.append("BECAUSE: Brian phones Brin channels · not Jane receptionist")
    body = "\n".join(lines) + "\n"
    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · cbox_watch\nupdated={ts}\nKIND=REAL\n"
        "Watch convert_inbox *cbox*.mp4 · stamp CBOX_WATCH_LATEST · Jane too busy for phones.\n",
        encoding="utf-8",
    )
    try:
        bus.write_text(body, encoding="utf-8")
    except OSError:
        pass
    ok = root is not None
    return {
        "ok": ok,
        "cluster": "cbox_watch",
        "stub": False,
        "new": len(newish),
        "proof": str(proof),
        "bl": f"{'PASS' if ok else 'FAIL'} · cbox_watch · new={len(newish)} · {proof}",
    }
