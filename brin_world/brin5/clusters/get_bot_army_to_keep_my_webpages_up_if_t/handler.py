"""cluster=get_bot_army_to_keep_my_webpages_up_if_t · REAL · probe public doors · stamp downtime"""
from __future__ import annotations

import json
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# House doors Brian cares about · basics · hit counters later
DOORS = (
    ("hitme", "https://hitme.dev/"),
    ("shove", "https://shove.hitme.dev/"),
    ("scrape", "https://scrape.hitme.dev/"),
    ("brin", "https://brin.hitme.dev/"),
    ("jane", "https://jane.hitme.dev/"),
    ("jobs", "https://hitme.dev/jobs.html"),
)


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _probe(url: str, timeout: float = 8.0) -> tuple[str, int]:
    """Return (code_str, ms). Prefer curl for real browser-ish GET."""
    try:
        out = subprocess.check_output(
            [
                "curl",
                "-sS",
                "-o",
                "/dev/null",
                "-w",
                "%{http_code} %{time_total}",
                "--max-time",
                str(int(timeout)),
                "-A",
                "brin-webpage-up/1.0",
                "-L",
                url,
            ],
            text=True,
            timeout=timeout + 2,
        ).strip()
        code_s, t_s = (out.split() + ["000", "0"])[:2]
        ms = int(float(t_s) * 1000)
        return code_s, ms
    except Exception:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "brin-webpage-up/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return str(getattr(r, "status", None) or r.getcode()), 0
        except Exception as e:
            return f"ERR:{type(e).__name__}", 0


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    proof = cluster / "PROOF.txt"
    bus = home / "fleet/bus/jane/BRIN_WEBPAGES_UP.txt"
    hist = home / "drop_pile/brin_world/projects/webpage_up/HISTORY.jsonl"
    hist.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    down = []
    for name, url in DOORS:
        code, ms = _probe(url)
        ok = code.isdigit() and 200 <= int(code) < 400
        rows.append({"name": name, "url": url, "code": code, "ms": ms, "ok": ok})
        if not ok:
            down.append(f"{name}={code}")

    lines = [
        f"WEBPAGES UP · {ts}",
        "KIND=REAL",
        "job: keep webpages up · probe doors · no downtime theater",
        f"doors={len(DOORS)} · down={len(down)}",
        "",
    ]
    for r in rows:
        mark = "OK" if r["ok"] else "DOWN"
        lines.append(f"  [{mark}] {r['name']:<8} {r['code']:>4}  {r['ms']:>5}ms  {r['url']}")
    if down:
        lines.append("")
        lines.append("ALERT: " + ", ".join(down))
        lines.append("NEXT: fix tunnel/nginx/dns · Brin army owns uptime basics")
    else:
        lines.append("")
        lines.append("BOTTOM LINE: all probed doors up · bad form avoided")
    lines.append("BECAUSE: stub→REAL · bot army watches pages · Jane lite")
    body = "\n".join(lines) + "\n"
    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · get_bot_army_to_keep_my_webpages_up_if_t\nupdated={ts}\nKIND=REAL\n"
        "Probe public hitme doors · stamp DOWN alerts · basics uptime.\n",
        encoding="utf-8",
    )
    try:
        bus.write_text(body, encoding="utf-8")
    except OSError:
        pass
    try:
        with hist.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": ts, "down": down, "rows": rows}, ensure_ascii=False) + "\n")
    except OSError:
        pass

    all_ok = not down
    return {
        "ok": all_ok,
        "cluster": "get_bot_army_to_keep_my_webpages_up_if_t",
        "stub": False,
        "down": down,
        "proof": str(proof),
        "bl": (
            f"{'PASS' if all_ok else 'ALERT'} · webpages_up · "
            f"down={len(down)} · {proof}"
        ),
    }
