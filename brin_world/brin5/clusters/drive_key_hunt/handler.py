"""cluster=drive_key_hunt · REAL · hunt Drive for key-ish names · paths only · never print secrets"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/mnt/shared/GoogleDrive/MyDrive")
# substring needles (casefold) — intentional secret-ish names
SUB_NEEDLES = (
    "secret",
    ".env",
    "github",
    "cb2",
    "token",
    "credential",
    "lester",
    "eatme",
)
# token needles — must appear as whole path tokens (avoids monkey⊃key)
TOKEN_NEEDLES = ("key", "keys", "pem", "ssh", "open", "env")
# extensions / suffix signals
SUFFIX_NEEDLES = (".pem", ".env", ".key", ".ppk")


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _tokens(name: str) -> set[str]:
    import re

    return {t for t in re.split(r"[^a-z0-9]+", name.casefold()) if t}


def _match(name: str) -> bool:
    low = name.casefold()
    if any(low.endswith(s) for s in SUFFIX_NEEDLES):
        return True
    if any(n in low for n in SUB_NEEDLES):
        return True
    toks = _tokens(name)
    if toks & set(TOKEN_NEEDLES):
        return True
    # id_rsa / id_ed25519 style
    if "id_rsa" in low or "id_ed25519" in low or "id_ecdsa" in low:
        return True
    return False


def _scan(root: Path, limit: int = 5000) -> list[dict]:
    hits: list[dict] = []
    if not root.is_dir():
        return hits
    for dirpath, _dirnames, filenames in os.walk(root, followlinks=False):
        for fn in filenames:
            if not _match(fn):
                continue
            p = Path(dirpath) / fn
            try:
                st = p.stat()
            except OSError:
                continue
            hits.append(
                {
                    "path": str(p),
                    "bytes": st.st_size,
                    "mtime": datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                }
            )
            if len(hits) >= limit:
                return hits
    return hits


def _important(hits: list[dict]) -> list[dict]:
    """Higher-signal subset for retrieve-later (still paths only).

    Full HITS stay in DRIVE_KEY_HUNT · this list is what Brian should copy off Drive.
    """
    import re

    out = []
    for h in hits:
        name = Path(h["path"]).name.casefold()
        toks = {t for t in re.split(r"[^a-z0-9]+", name) if t}
        # real secret-ish artifacts
        if name.endswith((".env", ".pem", ".key", ".ppk", ".crt", ".p12", ".pfx")):
            out.append(h)
            continue
        if any(x in name for x in ("id_rsa", "id_ed25519", "id_ecdsa", "credentials", "credential")):
            out.append(h)
            continue
        if toks & {"ssh", "pem", "github", "cb2", "eatme"}:
            out.append(h)
            continue
        if "github" in name or "cb2" in name or "eatme" in name:
            out.append(h)
            continue
        # key/keys token + not a story gdoc unless name clearly about keys/secrets
        if toks & {"key", "keys", "token", "tokens", "secret", "secrets", "env"}:
            # skip obvious prose titles (cholesterol⊃lester already filtered out of key)
            if name.endswith(".gdoc") and not (
                toks & {"key", "keys", "secret", "secrets", "token", "env", "ssh", "pem"}
            ):
                continue
            out.append(h)
            continue
        # lester keys / lester + key explicitly
        if "lester" in name and (toks & {"key", "keys", "secret", "token", "env", "ssh"}):
            out.append(h)
            continue
    return out


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    bus = home / "fleet/bus/jane/DRIVE_KEY_HUNT.txt"
    retrieve = home / "fleet/bus/jane/DRIVE_RETRIEVE_LATER.txt"
    left = home / "drop_pile/MOVE_PACK_20260712/LEFT_BEHIND.txt"
    proof = cluster / "PROOF.txt"

    hits = _scan(ROOT)
    important = _important(hits)

    lines = [
        f"DRIVE KEY HUNT · Brin · {ts}",
        "KIND=REAL",
        f"root={ROOT}",
        "LAW: paths+sizes+mtimes ONLY · NEVER print file contents · do not delete Drive",
        f"hit_count={len(hits)}",
        f"important_count={len(important)}",
        "",
        "HITS:",
    ]
    for h in hits:
        lines.append(f"  · {h['path']} · {h['bytes']}b · {h['mtime']}")
    if not hits:
        lines.append("  (none)")
    lines.append("")
    lines.append(f"BOTTOM LINE: {len(hits)} path hits · secrets not printed · Brian retrieve off Drive")
    lines.append("BECAUSE: Google $20 cap EXIT · keys must leave Drive · pack walks")
    body = "\n".join(lines) + "\n"

    proof.write_text(body, encoding="utf-8")
    (cluster / "LAST_RUN.txt").write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · drive_key_hunt\nupdated={ts}\nKIND=REAL\n"
        "Scan Drive for key-ish names · paths only · stamp DRIVE_KEY_HUNT + PROOF.\n",
        encoding="utf-8",
    )
    try:
        bus.parent.mkdir(parents=True, exist_ok=True)
        bus.write_text(body, encoding="utf-8")
    except OSError:
        pass

    # NEW important finds → retrieve / left-behind (paths only)
    prev_paths: set[str] = set()
    for note in (retrieve, left):
        if note.is_file():
            for line in note.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if line.startswith("/"):
                    prev_paths.add(line.split()[0])
    new_imp = [h for h in important if h["path"] not in prev_paths]
    note_lines = [
        f"DRIVE RETRIEVE LATER · paths only · {ts}",
        "LAW: do not delete Drive · copy when Brian picks land · secrets never printed here",
        f"new_important={len(new_imp)} · important_total={len(important)}",
        "",
    ]
    for h in important:
        tag = "NEW" if h["path"] not in prev_paths else "seen"
        note_lines.append(f"  · [{tag}] {h['path']} · {h['bytes']}b · {h['mtime']}")
    note_body = "\n".join(note_lines) + "\n"
    try:
        retrieve.write_text(note_body, encoding="utf-8")
    except OSError:
        pass
    try:
        left.parent.mkdir(parents=True, exist_ok=True)
        left.write_text(
            "LEFT_BEHIND · Drive key-ish paths still on Google · "
            + ts
            + "\n"
            + "WORD: rooms burn · pack walks · brain≠vault\n"
            + note_body,
            encoding="utf-8",
        )
    except OSError:
        pass

    return {
        "ok": True,
        "cluster": "drive_key_hunt",
        "stub": False,
        "hits": len(hits),
        "important": len(important),
        "new_important": len(new_imp),
        "proof": str(proof),
        "bl": f"PASS · drive_key_hunt · hits={len(hits)} · important={len(important)} · {proof}",
    }
