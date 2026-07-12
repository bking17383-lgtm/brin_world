"""cluster=fear_fix · REAL · popular fears → one basic fix · beyond Bad Nephew"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# Popular fears · not clinical · one basic fix each · nephew is only one lane
FEARS = [
    {
        "id": "bad_date",
        "fear": "Bad date · weird call · trapped socially",
        "popular": True,
        "nephew_lane": True,
        "beyond": "Nephew covers this lane. Everything below needs a different fix.",
        "fix": "Open Bad Nephew · trusted contacts first · hold for help · leave.",
        "basic": "Contacts before the date. App is useless empty.",
        "link": "https://bad.hitme.dev/",
    },
    {
        "id": "alone_night",
        "fear": "Alone at night · house sounds · something wrong",
        "popular": True,
        "nephew_lane": False,
        "beyond": "A prank nephew character does not calm a dark house.",
        "fix": "One room walk · lights on path · one trusted ping · honest status (PARTIAL ok).",
        "basic": "Eyes + one human. Not more scrapes. Not spam Roku Home.",
        "link": "https://brin.hitme.dev/pages/roku/",
    },
    {
        "id": "cant_reach",
        "fear": "Can't reach family · phone dies · no answer",
        "popular": True,
        "nephew_lane": False,
        "beyond": "Nephew is for the date you're on — not the parent who won't pick up.",
        "fix": "Write 2 backup numbers on paper · one shared check-in time · voicemail that says when you'll call back.",
        "basic": "Paper survives dead phones. Ritual beats panic refresh.",
        "link": "",
    },
    {
        "id": "money_rent",
        "fear": "Money / rent / house oxygen runs out",
        "popular": True,
        "nephew_lane": False,
        "beyond": "Comedy apps don't pay $11k. Liquidating the house for GPUs is not courage.",
        "fix": "Nearest cash path first (goods you already own) · boring work floor · kill idle burn.",
        "basic": "Samp inventory/sell · kill Vast when idle · refuse house liquidation for toys.",
        "link": "",
    },
    {
        "id": "tech_fails",
        "fear": "Tech fails when you need it (TV / remote / 'smart' house)",
        "popular": True,
        "nephew_lane": False,
        "beyond": "Nephew can't flip Roku Permissive. Fancy without basics = fake alive.",
        "fix": "Name the basic miss · stop retry loops · one human setting flip · stamp PARTIAL honestly.",
        "basic": "403 = policy. Permissive on stick. Screen share > spam.",
        "link": "https://brin.hitme.dev/pages/roku/",
    },
    {
        "id": "scam_urgency",
        "fear": "Scam urgency · 'wire now' · fake authority",
        "popular": True,
        "nephew_lane": False,
        "beyond": "A nephew joke is not a fraud filter. Urgency is the weapon.",
        "fix": "STOP · hang up · call the org on a number you already own · never root/wire from a cold ask.",
        "basic": "Official API / own desk only. Refuse Schwab-root fantasies.",
        "link": "",
    },
    {
        "id": "stove_door",
        "fear": "Did I leave the stove on / door unlocked?",
        "popular": True,
        "nephew_lane": False,
        "beyond": "Character apps don't close doors. Ritual does.",
        "fix": "Same exit checklist every time: stove · locks · lights path · phone + keys.",
        "basic": "One laminated card by the door beats memory theater.",
        "link": "",
    },
    {
        "id": "away_home",
        "fear": "Kids / pets / home while I'm away",
        "popular": True,
        "nephew_lane": False,
        "beyond": "Nephew is for your body on a date — not proof the house is fine.",
        "fix": "One check channel you trust · one person who has a key · one return time said out loud.",
        "basic": "Own the channel. Partial truth > fake 'all systems green'.",
        "link": "https://brin.hitme.dev/",
    },
    {
        "id": "useless",
        "fear": "I'm useless / replaceable / forgotten",
        "popular": True,
        "nephew_lane": False,
        "beyond": "Level meters and nephew skins don't prove you matter.",
        "fix": "One real job finished today that another human can use · proof on disk or in their hands.",
        "basic": "REAL work + proof > Tamagotchi XP. Grow the thing that ships.",
        "link": "",
    },
    {
        "id": "death_meaning",
        "fear": "Death · meaning · why build anything",
        "popular": True,
        "nephew_lane": False,
        "beyond": "A bad-nephew gag is too small for the big fear. Don't sell therapy.",
        "fix": "Name who this is for · do one act of care · keep moral lines (house, widow frame, refuse harm).",
        "basic": "Purpose is practiced. Freedom to dream ≠ force-liquidate love.",
        "link": "",
    },
]


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    project = home / "drop_pile/brin_world/projects/common_fear"
    project.mkdir(parents=True, exist_ok=True)

    nephew_n = sum(1 for f in FEARS if f.get("nephew_lane"))
    beyond_n = len(FEARS) - nephew_n

    catalog = {
        "updated": ts,
        "law": "beyond Bad Nephew · popular fears · one basic fix · no therapy claims",
        "nephew": "https://bad.hitme.dev/",
        "page": "https://brin.hitme.dev/pages/common-fear/",
        "counts": {"total": len(FEARS), "nephew_lane": nephew_n, "beyond": beyond_n},
        "fears": FEARS,
    }
    (project / "FEARS.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    (cluster / "FEARS.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"COMMON FEAR · beyond Bad Nephew · {ts}",
        "=" * 72,
        "Bad Nephew = bad date / weird call / hold for help.",
        "This kid = popular fears with one basic fix each · nephew is only 1 lane.",
        "",
        f"TOTAL={len(FEARS)} · NEPHEW_LANE={nephew_n} · BEYOND={beyond_n}",
        "",
    ]
    for f in FEARS:
        tag = "NEPHEW" if f["nephew_lane"] else "BEYOND"
        lines += [
            f"── {tag} · {f['id']}",
            f"FEAR: {f['fear']}",
            f"WHY NOT ONLY NEPHEW: {f['beyond']}",
            f"FIX: {f['fix']}",
            f"BASIC: {f['basic']}",
            "",
        ]
    lines += [
        "PAGE: https://brin.hitme.dev/pages/common-fear/",
        "NEPHEW: https://bad.hitme.dev/",
        "BOTTOM LINE: fix popular fears with basics · character app ≠ whole answer",
        "",
    ]
    body = "\n".join(lines)
    proof = cluster / "PROOF.txt"
    proof.write_text(body, encoding="utf-8")
    (project / "LAST.txt").write_text(body, encoding="utf-8")
    # product pack · skinny · beyond nephew
    pack_lines = [
        f"# Common Fear Pack · beyond Bad Nephew · {ts}",
        "",
        "One popular fear · one basic fix. Nephew is only the bad-date lane.",
        "",
        "| Fear | Fix | Basic |",
        "|------|-----|-------|",
    ]
    for f in FEARS:
        pack_lines.append(
            f"| {f['fear']} | {f['fix']} | {f['basic']} |"
        )
    pack_lines += [
        "",
        f"Nephew app: https://bad.hitme.dev/",
        f"Page: https://brin.hitme.dev/pages/common-fear/",
        "",
        "## Ship checklist",
        "- [ ] Page lists beyond-nephew fears (not only character gag)",
        "- [ ] Each card has ONE basic (no therapy essay)",
        "- [ ] Disk FEARS.json = source of truth",
        "",
    ]
    pack_body = "\n".join(pack_lines)
    (project / "PACK.md").write_text(pack_body, encoding="utf-8")
    (cluster / "PACK.md").write_text(pack_body, encoding="utf-8")
    try:
        (home / "fleet/bus/jane/COMMON_FEAR_PROOF.txt").write_text(body, encoding="utf-8")
        (home / "fleet/bus/jane/COMMON_FEAR_PACK.txt").write_text(pack_body, encoding="utf-8")
    except OSError:
        pass
    (cluster / "JOB.txt").write_text(
        f"JOB · fear_fix\nupdated={ts}\nKIND=REAL\n"
        "Popular fears → one basic fix · beyond Bad Nephew · write PACK.md.\n",
        encoding="utf-8",
    )
    return {
        "ok": True,
        "cluster": "fear_fix",
        "event": event,
        "proof": str(proof),
        "total": len(FEARS),
        "beyond": beyond_n,
        "pack": str(project / "PACK.md"),
        "bl": f"PASS · fear_fix · {len(FEARS)} fears · {beyond_n} beyond nephew · PACK.md",
    }
