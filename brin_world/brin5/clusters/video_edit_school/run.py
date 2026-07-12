#!/usr/bin/env python3
"""Brin kid · VIDEO EDIT SCHOOL · not OCR.

Teaches / practices ffmpeg cuts · web encodes · soonsoon lander packs.
Brian: use Brin on video editing · send her to school · don't burn OCR.
"""
from __future__ import annotations

import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
ROOT = Path(__file__).resolve().parent
PACK = ROOT / "pack"
PROOF = PACK / "PROOF_LAST.txt"
STATUS = PACK / "STATUS_LAST.txt"
LESSONS = PACK / "LESSONS.jsonl"
CBOX = Path("/mnt/shared/GoogleDrive/MyDrive/convert_inbox")
SOON = HOME / "jane/brin_talk/static_soonsoon/media"
OUT = HOME / "drop_pile/brin_world/video_school"


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def ensure() -> None:
    for p in (PACK, OUT, SOON):
        p.mkdir(parents=True, exist_ok=True)


def _run(cmd: list[str], timeout: int = 120) -> tuple[bool, str]:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, timeout=timeout, text=True)
        return True, out[-400:]
    except Exception as e:
        return False, str(e)[:300]


def lesson_probe_latest() -> dict:
    """Chronology-aware: list newest cbox mp4s · no OCR."""
    ensure()
    rows = []
    if CBOX.is_dir():
        vids = sorted(CBOX.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)[:12]
        for p in vids:
            st = p.stat()
            rows.append(
                {
                    "name": p.name,
                    "mtime": datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(timespec="seconds"),
                    "bytes": st.st_size,
                }
            )
    path = PACK / "CBOX_CHRONOLOGY.json"
    path.write_text(json.dumps({"t": _now(), "newest_first": rows}, indent=2), encoding="utf-8")
    return {"ok": True, "n": len(rows), "newest": (rows[0]["name"] if rows else None)}


def lesson_web_encode(src: Path | None = None) -> dict:
    """Practice: encode a short web mp4 for soonsoon (H.264 · ~720p · faststart)."""
    ensure()
    if src is None:
        # prefer newest *Fix* / lander / tester instructional — not OCR dumps
        cands = []
        if CBOX.is_dir():
            for pat in ("*Fix*.mp4", "*lander*.mp4", "*tester*.mp4", "video*.mp4"):
                cands.extend(CBOX.glob(pat))
        cands = sorted(set(cands), key=lambda p: p.stat().st_mtime, reverse=True)
        src = cands[0] if cands else None
    if not src or not src.is_file():
        return {"ok": False, "bl": "FAIL · no source video for school encode"}
    dest = OUT / f"school_{src.stem}_web.mp4"
    # short practice clip ≤45s · don't burn the box
    ok, msg = _run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            "0",
            "-t",
            "45",
            "-i",
            str(src),
            "-vf",
            "scale='min(720,iw)':-2",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "28",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        timeout=180,
    )
    row = {
        "t": _now(),
        "lesson": "web_encode",
        "src": str(src),
        "dest": str(dest) if ok else None,
        "ok": ok,
        "note": msg[:200],
    }
    with LESSONS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return row


def run() -> dict:
    ensure()
    chrono = lesson_probe_latest()
    enc = lesson_web_encode()
    bl = (
        f"BRIN VIDEO SCHOOL · {_now()}\n"
        f"LAW: video edit school · NOT OCR burnout\n"
        f"CHRONOLOGY newest={chrono.get('newest')} n={chrono.get('n')}\n"
        f"ENCODE ok={enc.get('ok')} dest={enc.get('dest')}\n"
        f"PROOF: {PROOF}\n"
    )
    PROOF.write_text(bl, encoding="utf-8")
    STATUS.write_text(bl, encoding="utf-8")
    print(bl)
    return {"ok": True, "bl": bl, "chrono": chrono, "encode": enc}


if __name__ == "__main__":
    run()
