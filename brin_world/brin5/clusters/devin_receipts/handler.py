"""cluster=devin_receipts · REAL · Brin gets receipts · Jane leads · no phone tag

HONEST LAW:
  · delivered_disk ≠ received
  · receipt = Devin-side ACK after delivery ts only
  · never score Jane/leader/nag/outbox text as ACK
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

# Jane/crew stamps that mention ACK tokens — never count as Devin receipts
_SKIP_NAMES = {
    "RECEIPTS_LATEST.txt",
    "RECEIPT_NAG.txt",
    "DELIVERIES.jsonl",
    "LEADER_RECEIPTS_BRIN.txt",
    "JANE_REFLECT_FOR_BRIN.txt",
    "BRIN_JANE_CARRY.txt",
    "CBOX_PATH_TRUTH.txt",
    "PIVOT_NO_GOOGLE_SHELLS.txt",
}


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _parse_ts(s: str | None) -> float | None:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _is_jane_noise(p: Path, text: str) -> bool:
    if p.name in _SKIP_NAMES:
        return True
    if p.name.startswith("LEADER_") or p.name.startswith("JANE_"):
        return True
    low = text[:800].lower()
    if "from: jane" in low and "to: devin" in low:
        return True
    if "you must ack" in low or "receipts due" in low or "receipts still open" in low:
        return True
    if "brin bot" in low and "need_ack" in low:
        return True
    return False


def _find_acks(home: Path, need: str, after_ts: float | None) -> list[str]:
    need_u = need.upper().strip()
    if not need_u or need_u == "ACK":
        return []

    # 1) dedicated receipt file wins
    dedicated = home / "fleet/bus/devin/receipts" / f"{need_u}.txt"
    hits: list[str] = []
    if dedicated.is_file():
        try:
            st = dedicated.stat()
            if after_ts is None or st.st_mtime >= after_ts - 5:
                hits.append(str(dedicated))
                return hits
        except OSError:
            pass

    # 2) from_devin inbox only (Devin → Jane)
    from_inbox = home / "drop_pile/from_devin/inbox"
    if from_inbox.is_dir():
        for p in from_inbox.glob("*.txt"):
            try:
                st = p.stat()
                if after_ts is not None and st.st_mtime < after_ts - 5:
                    continue
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if _is_jane_noise(p, text):
                continue
            head = text[:500].upper()
            if (
                need_u in head
                or f"SUBJECT: {need_u}" in head
                or text.strip().upper().startswith(need_u)
            ):
                hits.append(str(p))

    # 3) explicit *ACK* files under fleet/bus/devin/receipts only
    rdir = home / "fleet/bus/devin/receipts"
    if rdir.is_dir():
        for p in rdir.iterdir():
            if not p.is_file():
                continue
            if need_u not in p.name.upper():
                continue
            try:
                st = p.stat()
                if after_ts is not None and st.st_mtime < after_ts - 5:
                    continue
            except OSError:
                continue
            hits.append(str(p))

    # dedupe
    out: list[str] = []
    seen: set[str] = set()
    for h in hits:
        if h not in seen:
            seen.add(h)
            out.append(h)
    return out[:5]


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    proof = cluster / "PROOF.txt"
    bus = home / "fleet/bus/jane/RECEIPTS_LATEST.txt"
    ledger_p = home / "fleet/bus/jane/receipts/DELIVERIES.jsonl"
    from_inbox = home / "drop_pile/from_devin/inbox"
    to_inbox = home / "drop_pile/to_devin/inbox"
    receipts_dir = home / "fleet/bus/devin/receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)

    deliveries = []
    if ledger_p.is_file():
        for ln in ledger_p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                try:
                    deliveries.append(json.loads(ln))
                except json.JSONDecodeError:
                    pass

    replies = []
    if from_inbox.is_dir():
        for p in sorted(from_inbox.glob("*.txt"), key=lambda x: x.stat().st_mtime, reverse=True)[:8]:
            replies.append({
                "file": p.name,
                "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                "bytes": p.stat().st_size,
            })

    last_reply_ts = None
    if replies:
        try:
            last_reply_ts = from_inbox.joinpath(replies[0]["file"]).stat().st_mtime
        except OSError:
            pass

    received_clean = []
    strict_pending = []
    for d in deliveries:
        need = (d.get("need_ack") or "").upper().strip()
        if not need:
            continue
        after = _parse_ts(d.get("ts"))
        paths = _find_acks(home, need, after)
        if paths:
            received_clean.append({**d, "ack_paths": paths[:3], "status": "RECEIVED"})
        else:
            strict_pending.append({**d, "status": "NO_RECEIPT"})

    newest_need_ts = None
    for d in deliveries:
        if not d.get("need_ack"):
            continue
        t = _parse_ts(d.get("ts"))
        if t is not None and (newest_need_ts is None or t > newest_need_ts):
            newest_need_ts = t
    silent = newest_need_ts is not None and (
        last_reply_ts is None or last_reply_ts < newest_need_ts
    )

    lines = [
        f"DEVIN RECEIPTS · Brin bot · {ts}",
        "KIND=REAL",
        "LAW: Jane leads · Brin gets receipts · always · Devin-side post-delivery ACK only",
        f"to_devin_inbox_files={len(list(to_inbox.glob('*.txt'))) if to_inbox.is_dir() else 0}",
        f"from_devin_replies={len(replies)}",
        f"last_from_devin={replies[0]['file'] + ' · ' + replies[0]['mtime'] if replies else 'NONE'}",
        f"RECEIVED={len(received_clean)} · PENDING={len(strict_pending)}",
        "",
    ]
    if received_clean:
        lines.append("RECEIVED:")
        for d in received_clean:
            lines.append(f"  ✓ {d.get('id')} · {d.get('subj')} · {d.get('ack_paths')}")
    if strict_pending:
        lines.append("NO RECEIPT (nag):")
        for d in strict_pending:
            lines.append(f"  ✗ {d.get('id')} · need {d.get('need_ack')} · {d.get('subj')}")
            lines.append(
                f"      ask Dev: bash ~/jane/mail/devin-msg.sh to-jane \"{d.get('need_ack')}\" \"OK\""
            )
    if silent:
        lines.append(
            "ALERT: no from_devin AFTER tracked deliveries — Dev not polling (last reply Jul 11)"
        )
    lines.append("")
    lines.append(
        "BOTTOM LINE: "
        + (
            f"{len(strict_pending)} receipts missing · Brin watching"
            if strict_pending
            else "all tracked receipts present"
        )
    )
    lines.append("BECAUSE: leader orders · bots verify · not Jane receptionist")
    body = "\n".join(lines) + "\n"
    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · devin_receipts\nupdated={ts}\nKIND=REAL\n"
        "Devin-side ACK only · stamp RECEIPTS_LATEST.\n",
        encoding="utf-8",
    )
    (cluster / "README.txt").write_text(
        "devin_receipts · Brin · honest Devin-side post-delivery ACKs\n",
        encoding="utf-8",
    )
    try:
        bus.write_text(body, encoding="utf-8")
        (home / "fleet/bus/devin/RECEIPTS_LATEST.txt").write_text(body, encoding="utf-8")
    except OSError:
        pass

    nag = home / "fleet/bus/devin/RECEIPT_NAG.txt"
    if strict_pending:
        nag.write_text(
            f"RECEIPT NAG · {ts}\n"
            + "\n".join(f"- {d.get('need_ack')}: {d.get('subj')}" for d in strict_pending)
            + "\n\nReply:\n"
            + "  bash ~/jane/mail/devin-msg.sh to-jane \"TOKEN\" \"OK\"\n"
            + "  echo OK > ~/fleet/bus/devin/receipts/TOKEN.txt\n",
            encoding="utf-8",
        )
    elif nag.exists():
        nag.write_text(f"CLEAR · {ts} · all tracked receipts present\n", encoding="utf-8")

    return {
        "ok": True,
        "cluster": "devin_receipts",
        "stub": False,
        "pending": len(strict_pending),
        "received": len(received_clean),
        "silent": silent,
        "proof": str(proof),
        "bl": (
            f"{'ALERT' if strict_pending or silent else 'PASS'} · receipts · "
            f"pending={len(strict_pending)} recv={len(received_clean)} · {proof}"
        ),
    }
