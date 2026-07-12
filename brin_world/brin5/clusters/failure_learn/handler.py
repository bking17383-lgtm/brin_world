"""cluster=failure_learn · REAL · corpus of failures → lessons (own what we touch)"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _field(text: str, key: str) -> str:
    m = re.search(rf"(?m)^{re.escape(key)}:\s*(.*)$", text)
    return (m.group(1).strip() if m else "")


def handle(event: dict) -> dict:
    home = Path.home()
    project = home / "drop_pile/brin_world/projects/failure_corpus"
    incidents = project / "incidents"
    lessons = project / "lessons"
    index = project / "index"
    for d in (incidents, lessons, index):
        d.mkdir(parents=True, exist_ok=True)

    rows = []
    for p in sorted(incidents.glob("*.txt")):
        if p.name.upper().startswith("EMPTY"):
            continue
        body = p.read_text(encoding="utf-8", errors="replace")
        rows.append(
            {
                "file": p.name,
                "what": _field(body, "WHAT") or p.stem,
                "symptom": _field(body, "SYMPTOM"),
                "root": _field(body, "ROOT"),
                "basic": _field(body, "BASIC_MISS") or (
                    "\n".join(
                        ln[2:] for ln in body.splitlines() if ln.strip().startswith("·")
                    )[:300]
                ),
                "status": _field(body, "STATUS"),
                "category": _field(body, "CATEGORY"),
            }
        )

    open_n = sum(1 for r in rows if "OPEN" in (r["status"] or "").upper())
    fixed_n = sum(1 for r in rows if "FIXED" in (r["status"] or "").upper())

    # lessons digest
    lesson_lines = [
        f"# FAILURE LESSONS · {_now()}",
        "",
        "## Law",
        "- Own anything we touch (Roku, Bluetooth, pages, mail, GPU).",
        "- Basic crap makes fancy stuff work (perms, Permissive, chmod, auth, proof).",
        "- Failures enter incidents/ · this bot codifies lessons · never invent.",
        "",
        "## Patterns",
    ]
    cats: dict[str, int] = {}
    for r in rows:
        for c in (r["category"] or "uncategorized").split("·"):
            c = c.strip()
            if c:
                cats[c] = cats.get(c, 0) + 1
    for c, n in sorted(cats.items(), key=lambda x: -x[1]):
        lesson_lines.append(f"- **{c}**: {n} incident(s)")

    lesson_lines += ["", "## Open (own next)", ""]
    for r in rows:
        if "OPEN" in (r["status"] or "").upper() or "PARTIAL" in (r["status"] or "").upper():
            lesson_lines.append(f"- {r['file']}: {r['what'][:120]}")
            if r["root"]:
                lesson_lines.append(f"  - root: {r['root'][:160]}")

    lesson_lines += ["", "## Fixed (keep the basic)", ""]
    for r in rows:
        if "FIXED" in (r["status"] or "").upper():
            lesson_lines.append(f"- {r['file']}: {r['what'][:120]}")

    lesson_lines += [
        "",
        "## Runnable checks (Brin)",
        "- IF device control 403 → STOP spam · check permission/Permissive · log incident",
        "- IF public page 403 after deploy → chmod a+rX before debugging fancy CSS",
        "- IF we 'touch' BT/USB/Roku → require discover→trust→control→proof or OPEN incident",
        "- IF fancy feature ships without basic auth/perms checklist → FAIL review",
        "",
    ]
    lesson_body = "\n".join(lesson_lines) + "\n"
    lesson_path = lessons / "LESSONS.md"
    lesson_path.write_text(lesson_body, encoding="utf-8")

    idx = index / "INDEX.txt"
    idx.write_text(
        f"FAILURE CORPUS INDEX · {_now()}\n"
        f"incidents={len(rows)} openish={open_n} fixed={fixed_n}\n"
        + "\n".join(
            f"{r['status'][:20]:<20} {r['file']} · {r['what'][:80]}" for r in rows
        )
        + "\n",
        encoding="utf-8",
    )

    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text(
        f"FAILURE_LEARN · {_now()}\nKIND=REAL\n"
        f"incidents={len(rows)} openish={open_n} fixed={fixed_n}\n"
        f"lessons={lesson_path}\nindex={idx}\n"
        f"law=own what we touch · basics before fancy\n",
        encoding="utf-8",
    )
    try:
        bus = home / "fleet/bus/jane/FAILURE_LEARN_LATEST.txt"
        bus.write_text(lesson_body[:4000], encoding="utf-8")
    except OSError:
        pass

    (Path(__file__).resolve().parent / "JOB.txt").write_text(
        f"JOB · failure_learn\nupdated={_now()}\nKIND=REAL\n"
        "Ingest failure_corpus/incidents → lessons/LESSONS.md · own what we touch.\n",
        encoding="utf-8",
    )

    return {
        "ok": True,
        "cluster": "failure_learn",
        "event": event,
        "proof": str(proof),
        "bl": f"PASS · failure_learn · n={len(rows)} openish={open_n} fixed={fixed_n}",
    }
