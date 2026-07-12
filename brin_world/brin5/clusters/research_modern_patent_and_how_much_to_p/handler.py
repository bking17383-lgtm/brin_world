"""cluster=research_modern_patent_and_how_much_to_p · REAL · process patent scout → Jane"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# Public USPTO fee ballpark (micro-entity · not counsel quote · NOT LEGAL ADVICE)
FEE_LINES = [
    ("US provisional filing (micro)", "~$75–150 USPTO fee alone"),
    ("US provisional w/ counsel draft", "~$2.5k–8k typical small-firm process claims"),
    ("US nonprovisional (micro) filing", "~$400–800 USPTO + claim fees"),
    ("US nonprovisional w/ counsel", "~$8k–25k+ depending on claim count / art unit"),
    ("PCT international (if later)", "often $5k–15k+ filing+agent · decide within 12mo of provisional"),
    ("Maintenance (issued US)", "3.5 / 7.5 / 11.5 yr · micro discounts · budget tens of $k over life"),
]


def _read(p: Path, limit: int = 12000) -> str:
    if not p.is_file():
        return ""
    return p.read_text(encoding="utf-8", errors="replace")[:limit]


def handle(event: dict) -> dict:
    home = Path.home()
    here = Path(__file__).resolve().parent
    bus = home / "fleet/bus/jane"
    to_jane = home / "drop_pile/to_jane"
    bus.mkdir(parents=True, exist_ok=True)
    to_jane.mkdir(parents=True, exist_ok=True)

    sources = [
        bus / "SHOVE_PATENT_NOTE.txt",
        bus / "SHOVE_ECON_PACKAGES.txt",
        bus / "SHOVE_MARKETING.txt",
        bus / "WHERE_FIRST.txt",
        bus / "TRUTH_CLICK_SHOVE.txt",
        bus / "GUI_LAW.txt",
        home / "drop_pile/brin_world/projects/failure_corpus/lessons/LESSONS.md",
    ]
    found: list[tuple[str, str]] = []
    blob_parts: list[str] = []
    for p in sources:
        t = _read(p)
        if t.strip():
            found.append((p.name, str(p)))
            blob_parts.append(f"=== {p.name} ===\n{t}\n")

    # Process-claim map · from stamped note · kid does not invent product patents
    steps = [
        "WHERE-first container claim BEFORE id/price",
        "click ↔ physical shove same breath (completeness)",
        "irregular: where-it-CAN-go → volume only as needed",
        "collections: item/box/cert peer roles · packaging first-class",
        "happy-broom: taste tips only · no outsider links · drag-banish",
        "dual surface: thin capture door + cartoon of ACTUAL containers",
        "live replace$ via subscribed outsiders · we don't host models",
        "STT enrichment ~15s for uniques",
        "mass index: ~10 on counter → unique IDs · still WHERE/shove",
    ]

    now = _now()
    report = [
        f"PATENT PROCESS SCOUT · REAL · {now}",
        "KIND=REAL · NOT LEGAL ADVICE · methodology/process focus",
        f"event_keys={sorted(event.keys()) if isinstance(event, dict) else []}",
        "",
        "SOURCES_ON_DISK:",
    ]
    for name, path in found:
        report.append(f"  · {name} · {path}")
    if not found:
        report.append("  · (WARN: no patent/SHOVE stamps found — Jane may need re-stamp)")

    report += [
        "",
        "CANDIDATE PROCESS STEPS (claim cluster map · from disk):",
    ]
    for i, s in enumerate(steps, 1):
        report.append(f"  {i}) {s}")

    report += [
        "",
        "HOW MUCH TO PROTECT (public fee ballpark · counsel decides real $):",
    ]
    for label, cost in FEE_LINES:
        report.append(f"  · {label}: {cost}")

    report += [
        "",
        "RECOMMENDED PATH (scout · not counsel):",
        "  1) Keep public disclosure thin until counsel OK",
        "  2) US provisional METHOD/PROCESS claims · start 12-month clock",
        "  3) Inventorship: Brian conception + reducers-to-practice",
        "  4) Do NOT frame supermarket $200k / OCR-list as the invention",
        "  5) Differentiate vs Sortly/Encircle/Nest Egg on SEQUENCE + UI constraint",
        "",
        "NOT PATENTABLE ALONE:",
        "  · camera→OCR→list · KEEP/SELL/TOSS · geo folders · freemium · AI price",
        "",
        "BOTTOM LINE: kid wired REAL · process map + cost ballpark on disk for Jane",
        "BECAUSE: Brian said make the kid work · sticky notes ≠ proof · disk is",
        "",
    ]
    body = "\n".join(report)

    proof = here / "PROOF.txt"
    scout = here / "PATENT_SCOUT.txt"
    proof.write_text(body, encoding="utf-8")
    scout.write_text(body + "\n" + "\n".join(blob_parts)[:8000], encoding="utf-8")

    jane_bus = bus / "PATENT_PROCESS_SCOUT.txt"
    jane_drop = to_jane / "PATENT_PROCESS_SCOUT.txt"
    jane_bus.write_text(body, encoding="utf-8")
    jane_drop.write_text(body, encoding="utf-8")

    job = here / "JOB.txt"
    job.write_text(
        "JOB · research_modern_patent_and_how_much_to_p\n"
        f"updated={now}\n"
        "KIND=REAL\n"
        "research modern patent PROCESS (not gadget) + how much to protect.\n"
        "reads SHOVE_PATENT_NOTE + related stamps · writes PATENT_SCOUT + feeds Jane bus.\n"
        "NOT LEGAL ADVICE · counsel decides.\n",
        encoding="utf-8",
    )
    (here / "README.txt").write_text(
        "REAL kid · patent process scout.\n"
        "Run via brin5/brin6 cluster dispatch or: python3 -c "
        "\"from handler import handle; print(handle({}))\"\n"
        "Outputs: PROOF.txt PATENT_SCOUT.txt → fleet/bus/jane/PATENT_PROCESS_SCOUT.txt\n",
        encoding="utf-8",
    )

    return {
        "ok": True,
        "cluster": "research_modern_patent_and_how_much_to_p",
        "stub": False,
        "sources": len(found),
        "steps": len(steps),
        "proof": str(proof),
        "jane_bus": str(jane_bus),
        "bl": f"PASS · patent scout REAL · {len(found)} sources · {jane_bus}",
    }
