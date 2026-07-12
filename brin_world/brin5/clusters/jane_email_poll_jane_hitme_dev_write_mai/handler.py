"""cluster=jane_email_bot · REAL · Jane's email bot (Brin-made · Jane 1:1 wired).

Purpose of Brin = make bots. This one is Jane's mail hands:
  · poll jane@hitme.dev / unseen
  · stamp MAIL_NAG_JANE.txt + cluster PROOF
  · optional send via jane-mail.sh (leave-msg · no agent loops)

event keys:
  send: bool · if true + subject/body → jane-mail.sh
  subject / body / to: optional send fields
"""
from __future__ import annotations

import email
import imaplib
import subprocess
from datetime import datetime, timezone
from email.header import decode_header
from pathlib import Path

CLUSTER = "jane_email_poll_jane_hitme_dev_write_mai"
HOME = Path.home()
BUS = HOME / "fleet/bus/jane"
MAIL_SH = HOME / "jane/mail/jane-mail.sh"


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _load_mail_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for f in (
        HOME / "jane/mail/secrets.env",
        HOME / ".stan/gmail.env",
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


def _poll(env: dict[str, str]) -> tuple[list[str], str | None]:
    user = env.get("GMAIL_USER") or env.get("MAIL_USER") or ""
    pwd = env.get("GMAIL_APP_PASSWORD") or env.get("MAIL_PASS") or ""
    if not user or not pwd:
        return [], "no mail creds"
    hits: list[str] = []
    try:
        M = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=40)
        M.login(user, pwd)
        M.select("INBOX")
        typ, data = M.search(None, '(UNSEEN TO "jane@hitme.dev")')
        ids = (data[0] or b"").split()
        if not ids:
            typ, data = M.search(None, '(UNSEEN SUBJECT "jane")')
            ids = (data[0] or b"").split()
        for num in ids[-12:]:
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
        return [], str(e)
    return hits, None


def _send(subject: str, body: str, to: str = "") -> dict:
    if not MAIL_SH.is_file():
        return {"ok": False, "error": "jane-mail.sh missing"}
    cmd = ["bash", str(MAIL_SH), subject, body]
    if to.strip():
        cmd.append(to.strip())
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return {
            "ok": r.returncode == 0,
            "stdout": (r.stdout or "")[-400:],
            "stderr": (r.stderr or "")[-200:],
            "code": r.returncode,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


def handle(event: dict) -> dict:
    event = event or {}
    ts = _now()
    root = Path(__file__).resolve().parent
    proof = root / "PROOF.txt"
    env = _load_mail_env()
    if event.get("poll") is False:
        hits, err = [], None
    else:
        hits, err = _poll(env)

    send_result = None
    if event.get("send") and (event.get("subject") or event.get("body")):
        send_result = _send(
            str(event.get("subject") or "Jane email bot"),
            str(event.get("body") or ""),
            str(event.get("to") or ""),
        )

    body = (
        f"JANE EMAIL BOT · {ts}\n"
        f"KIND=REAL\n"
        f"cluster={CLUSTER}\n"
        f"made_by=Brin · wired_1to1=Jane\n"
        f"unseen_hits={len(hits)}\n"
        + (("POLL_ERR: " + err + "\n") if err else "")
        + ("\n".join(hits) if hits else "(none unseen matching)\n")
        + "\n"
        + (
            f"SEND: ok={send_result.get('ok')} · {(send_result.get('stdout') or send_result.get('error') or '')[:160]}\n"
            if send_result
            else "SEND: skipped (poll-only)\n"
        )
        + "LAW: leave-msg · no agent loops · Brin makes bots · Jane stays lite\n"
    )
    proof.write_text(body, encoding="utf-8")
    try:
        BUS.mkdir(parents=True, exist_ok=True)
        (BUS / "MAIL_NAG_JANE.txt").write_text(body, encoding="utf-8")
        (BUS / "JANE_EMAIL_BOT.txt").write_text(body, encoding="utf-8")
    except OSError:
        pass

    (root / "LAST_RUN.txt").write_text(
        f"ok={not err} hits={len(hits)} send={bool(send_result)} · {ts}\n",
        encoding="utf-8",
    )
    (root / "JOB.txt").write_text(
        f"JOB · {CLUSTER}\n"
        f"updated={ts}\n"
        f"KIND=REAL\n"
        f"Jane email bot · poll + optional jane-mail send · Brin-made · Jane 1:1 wired\n",
        encoding="utf-8",
    )
    ok = err is None and (send_result is None or send_result.get("ok"))
    return {
        "ok": ok,
        "cluster": CLUSTER,
        "event": {k: event.get(k) for k in ("send", "subject", "to") if k in event},
        "hits": len(hits),
        "send": send_result,
        "proof": str(proof),
        "bl": f"{'PASS' if ok else 'CHECK'} · jane_email_bot · hits={len(hits)}"
        + (f" · send={send_result.get('ok')}" if send_result else ""),
    }


if __name__ == "__main__":
    print(handle({"send": False}))
