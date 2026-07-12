"""cluster=always_check_mail_this_will_nag_anything · REAL · nag jane@hitme.dev inbox"""
from __future__ import annotations

import email
import imaplib
import os
from datetime import datetime, timezone
from email.header import decode_header
from pathlib import Path


def _load_mail_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for f in (
        Path.home() / "jane/mail/secrets.env",
        Path.home() / ".stan/gmail.env",
    ):
        if not f.is_file():
            continue
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def _dec(val: str | None) -> str:
    if not val:
        return ""
    out = []
    for chunk, enc in decode_header(val):
        out.append(
            chunk.decode(enc or "utf-8", errors="replace")
            if isinstance(chunk, bytes)
            else str(chunk)
        )
    return "".join(out)


def handle(event: dict) -> dict:
    ts = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    env = _load_mail_env()
    user = env.get("GMAIL_USER") or env.get("MAIL_USER") or ""
    pwd = env.get("GMAIL_APP_PASSWORD") or env.get("MAIL_PASS") or ""
    if not user or not pwd:
        proof.write_text(
            f"MAIL NAG · {ts}\nKIND=REAL\nFAIL · no mail creds\n",
            encoding="utf-8",
        )
        return {
            "ok": False,
            "cluster": "always_check_mail_this_will_nag_anything",
            "proof": str(proof),
            "bl": "FAIL · mail nag · no creds",
        }

    hits: list[str] = []
    try:
        M = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=40)
        M.login(user, pwd)
        M.select("INBOX")
        # unseen to jane@hitme.dev (Gmail search)
        typ, data = M.search(None, '(UNSEEN TO "jane@hitme.dev")')
        ids = (data[0] or b"").split()
        # also subject jane / brin recent
        if not ids:
            typ, data = M.search(None, '(UNSEEN SUBJECT "jane")')
            ids = (data[0] or b"").split()
        for num in ids[-10:]:
            typ, msg_data = M.fetch(num, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
            if typ != "OK" or not msg_data or not msg_data[0]:
                continue
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw if isinstance(raw, bytes) else b"")
            hits.append(
                f"FROM={_dec(msg.get('From'))} | SUBJ={_dec(msg.get('Subject'))} | DATE={_dec(msg.get('Date'))}"
            )
        M.logout()
    except Exception as e:
        proof.write_text(f"MAIL NAG · {ts}\nKIND=REAL\nFAIL · {e}\n", encoding="utf-8")
        return {
            "ok": False,
            "cluster": "always_check_mail_this_will_nag_anything",
            "proof": str(proof),
            "bl": f"FAIL · mail nag · {e}",
        }

    nag = Path.home() / "fleet/bus/jane/MAIL_NAG_JANE.txt"
    body = (
        f"MAIL NAG · jane@hitme.dev · {ts}\n"
        f"KIND=REAL\n"
        f"unseen_hits={len(hits)}\n"
        + ("\n".join(hits) if hits else "(none unseen matching)\n")
        + "\nLAW: nag until Jane wakes and executes\n"
    )
    proof.write_text(body, encoding="utf-8")
    try:
        nag.write_text(body, encoding="utf-8")
    except OSError:
        pass
    return {
        "ok": True,
        "cluster": "always_check_mail_this_will_nag_anything",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · mail nag · hits={len(hits)}",
    }
