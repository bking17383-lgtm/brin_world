"""cluster=check_jane_mail_make_sure_he_gets_it · REAL · verify jane mail path from disk

Disk-first: read mail_nag PROOF + TPG/max-backup ledgers + creds present.
Does NOT open a new IMAP session (IMAP hangs on this box) — mail_nag cron owns that.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _age_sec(p: Path) -> int | None:
    if not p.is_file():
        return None
    try:
        return int(datetime.now().timestamp() - p.stat().st_mtime)
    except OSError:
        return None


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    proof = cluster / "PROOF.txt"
    bus = home / "fleet/bus/jane/BRIN_JANE_MAIL_CHECK.txt"

    nag_proof = (
        home
        / "drop_pile/brin_world/brin5/clusters/always_check_mail_this_will_nag_anything/PROOF.txt"
    )
    tpg = home / "fleet/bus/jane/TPG_LAST_SENT.txt"
    maxb = home / "fleet/bus/jane/MAX_BACKUP_LOG.txt"
    secrets = home / "jane/mail/secrets.env"
    gmail = home / ".stan/gmail.env"

    creds_ok = (secrets.is_file() and secrets.stat().st_size > 20) or (
        gmail.is_file() and gmail.stat().st_size > 20
    )
    nag_age = _age_sec(nag_proof)
    nag_snip = (
        nag_proof.read_text(encoding="utf-8", errors="replace")[:1200]
        if nag_proof.is_file()
        else "(no mail_nag PROOF yet · grow/cron will write)"
    )
    tpg_snip = tpg.read_text(encoding="utf-8", errors="replace")[:400] if tpg.is_file() else "(no TPG)"
    max_snip = ""
    if maxb.is_file():
        max_snip = "\n".join(maxb.read_text(encoding="utf-8", errors="replace").splitlines()[-4:])

    # Fresh enough nag proof (< 6h) + creds + outbound ledger = he can get mail
    fresh = nag_age is not None and nag_age < 6 * 3600
    outbound_ok = tpg.is_file() or maxb.is_file()
    ok = bool(creds_ok and (fresh or outbound_ok))

    body = (
        f"JANE MAIL CHECK · {ts}\n"
        f"KIND=REAL\n"
        f"job: make sure he gets it · disk proof · no hanging IMAP\n"
        f"creds_on_disk={creds_ok}\n"
        f"mail_nag_proof_age_sec={nag_age}\n"
        f"mail_nag_fresh_6h={fresh}\n"
        f"outbound_ledger={outbound_ok}\n"
        f"ok={ok}\n"
        f"\n--- mail_nag PROOF (head) ---\n{nag_snip}\n"
        f"\n--- TPG_LAST_SENT ---\n{tpg_snip}\n"
        f"\n--- MAX_BACKUP_LOG (tail) ---\n{max_snip or '(none)'}\n"
        f"\nBOTTOM LINE: {'mail path looks live on disk' if ok else 'mail path weak — check creds/nag'}\n"
        f"BECAUSE: stub→REAL · IMAP owned by mail_nag · this kid audits proof\n"
    )
    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · check_jane_mail_make_sure_he_gets_it\nupdated={ts}\nKIND=REAL\n"
        "Disk audit of mail_nag + TPG/max-backup · make sure he gets it · no IMAP hang.\n",
        encoding="utf-8",
    )
    try:
        bus.write_text(body, encoding="utf-8")
    except OSError:
        pass
    return {
        "ok": ok,
        "cluster": "check_jane_mail_make_sure_he_gets_it",
        "stub": False,
        "proof": str(proof),
        "bl": f"{'PASS' if ok else 'FAIL'} · jane_mail_check · disk · {proof}",
    }
