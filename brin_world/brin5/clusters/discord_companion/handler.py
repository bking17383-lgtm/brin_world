"""cluster=discord_companion · REAL status · token check + inbox/outbox inventory (no secret print)"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    home = Path.home()
    env = home / ".stan/discord.env"
    root = Path(__file__).resolve().parent
    has_token = False
    if env.is_file():
        txt = env.read_text(encoding="utf-8", errors="replace")
        # detect key presence without printing value
        for line in txt.splitlines():
            if "TOKEN" in line.upper() and "=" in line and line.split("=", 1)[1].strip():
                has_token = True
                break
    inbox_n = len(list((root / "inbox").glob("*"))) if (root / "inbox").is_dir() else 0
    outbox_n = len(list((root / "outbox").glob("*"))) if (root / "outbox").is_dir() else 0
    learn_n = len(list((root / "learn").glob("*"))) if (root / "learn").is_dir() else 0
    proof = root / "PROOF.txt"
    ready = "READY" if has_token else "NEED_TOKEN"
    proof.write_text(
        f"DISCORD COMPANION · {ts}\n"
        f"KIND=REAL\n"
        f"token_present={has_token}\n"
        f"status={ready}\n"
        f"inbox_files={inbox_n} outbox_files={outbox_n} learn_files={learn_n}\n"
        f"start_hint=brin-discord · never accept secrets in Discord chat\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "discord_companion",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · discord_companion · {ready} · inbox={inbox_n}",
    }
