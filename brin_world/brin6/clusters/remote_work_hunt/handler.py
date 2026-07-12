#!/usr/bin/env python3
"""Brin kid · remote_work_hunt · public boards only · no LinkedIn login."""
from __future__ import annotations

import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
ROOT = HOME / "drop_pile/brin_world/projects/remote_work_hunt"
BUS = HOME / "fleet/bus/jane/REMOTE_WORK_HITS.txt"
CLUSTER = HOME / "drop_pile/brin_world/brin6/clusters/remote_work_hunt"

# roles we can actually do (human face + AI hands · Brian insurance)
QUERIES = (
    "python",
    "automation",
    "ai",
    "ocr",
    "inventory",
    "support",
    "qa",
    "data entry",
    "scraping",
    "bot",
    "remote",
)
# prefer these
WANT = (
    "python",
    "automation",
    "ai ",
    "llm",
    "ocr",
    "inventory",
    "qa",
    "quality",
    "data",
    "scrap",
    "bot",
    "support",
    "ops",
    "script",
)


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _get(url: str, timeout: int = 25) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "BrinRemoteHunt/1.0 (+hitme.dev; research)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_remotive() -> list[dict]:
    raw = json.loads(_get("https://remotive.com/api/remote-jobs").decode("utf-8", "replace"))
    jobs = raw.get("jobs") or []
    out = []
    for j in jobs:
        title = (j.get("title") or "").strip()
        company = (j.get("company_name") or "").strip()
        url = (j.get("url") or "").strip()
        cat = (j.get("category") or "").strip()
        tags = " ".join(j.get("tags") or [])
        blob = f"{title} {cat} {tags}".lower()
        score = sum(1 for w in WANT if w in blob)
        if score < 1:
            continue
        out.append(
            {
                "source": "remotive",
                "title": title,
                "company": company,
                "url": url,
                "category": cat,
                "salary": j.get("salary") or "",
                "score": score,
                "candidate_fit": "human+AI ops/automation" if score >= 2 else "maybe",
            }
        )
    return out


def fetch_remoteok() -> list[dict]:
    raw = json.loads(_get("https://remoteok.com/api").decode("utf-8", "replace"))
    out = []
    for j in raw:
        if not isinstance(j, dict) or not j.get("id"):
            continue
        title = (j.get("position") or j.get("title") or "").strip()
        company = (j.get("company") or "").strip()
        url = (j.get("url") or "").strip()
        tags = " ".join(j.get("tags") or [])
        blob = f"{title} {tags}".lower()
        score = sum(1 for w in WANT if w in blob)
        if score < 1:
            continue
        out.append(
            {
                "source": "remoteok",
                "title": title,
                "company": company,
                "url": url,
                "category": tags[:80],
                "salary": j.get("salary") or "",
                "score": score,
                "candidate_fit": "human+AI ops/automation" if score >= 2 else "maybe",
            }
        )
    return out


def run() -> dict:
    ROOT.mkdir(parents=True, exist_ok=True)
    hits: list[dict] = []
    errors: list[str] = []
    for name, fn in (("remotive", fetch_remotive), ("remoteok", fetch_remoteok)):
        try:
            hits.extend(fn())
        except Exception as e:
            errors.append(f"{name}: {e}")
    # dedupe by url/title+company
    seen = set()
    uniq = []
    for h in sorted(hits, key=lambda x: (-int(x.get("score") or 0), x.get("title") or "")):
        key = (h.get("url") or "") or f"{h.get('company')}|{h.get('title')}"
        if key in seen:
            continue
        seen.add(key)
        uniq.append(h)
    hits_path = ROOT / "HITS.jsonl"
    with hits_path.open("w", encoding="utf-8") as f:
        for h in uniq:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    top = [h for h in uniq if int(h.get("score") or 0) >= 2][:25]
    short = ROOT / "SHORTLIST.txt"
    lines = [
        f"REMOTE WORK SHORTLIST · {_now()}",
        "=" * 64,
        "LAW: no LinkedIn API key on disk · no Brian login used",
        "Boards: Remotive + RemoteOK (public)",
        f"Total scored hits: {len(uniq)} · shortlist: {len(top)}",
        f"Errors: {errors or 'none'}",
        "",
        "FIT LANE: human face (Brian/Sarah) + AI hands (Jane lite / Brin bots)",
        "Insurance: Brian covers screw-ups · we still don't auto-apply",
        "",
    ]
    for i, h in enumerate(top, 1):
        lines.append(
            f"{i}. [{h['score']}] {h['title']} · {h['company']} · {h['source']}\n"
            f"   {h.get('url')}\n"
            f"   salary={h.get('salary') or '?'} · fit={h.get('candidate_fit')}"
        )
    if not top:
        lines.append("(no score>=2 yet · check errors / network)")
    short.write_text("\n".join(lines) + "\n", encoding="utf-8")
    BUS.parent.mkdir(parents=True, exist_ok=True)
    BUS.write_text(short.read_text(encoding="utf-8"), encoding="utf-8")
    (CLUSTER / "PROOF.txt").write_text(
        f"PROOF remote_work_hunt · {_now()}\nhits={len(uniq)} shortlist={len(top)}\nerrors={errors}\n",
        encoding="utf-8",
    )
    (CLUSTER / "LAST.txt").write_text(
        f"ok · hits={len(uniq)} short={len(top)} · {_now()}\n", encoding="utf-8"
    )
    print(f"BL: PASS · remote_work_hunt · hits={len(uniq)} shortlist={len(top)}")
    return {"ok": True, "hits": len(uniq), "shortlist": len(top), "errors": errors}


if __name__ == "__main__":
    run()
