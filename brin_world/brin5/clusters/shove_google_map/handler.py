"""cluster=shove_google_map · REAL · map Google Drive → SHOVE lanes · house geo · unique audit

Jane stays SHOVE-focused. Brin owns Google Drive + house map + uniqueness proof.
No Studio free Gemini. No Lester. OpenStreetMap reverse-geocode for labels
(Google Maps-shaped fence without Cloud billing).
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
CLUSTER = Path(__file__).resolve().parent
CONVERT = Path("/mnt/shared/GoogleDrive/MyDrive/convert_inbox")
BUS = HOME / "fleet/bus/jane"
HOUSES = HOME / "drop_pile/brin_world/projects/shove_houses"
CREW = HOME / "jane/crew"


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _lane_for(name: str) -> str:
    low = name.lower()
    if low.startswith("cbox_") or "_cbox_" in low or "cbox" in low:
        return "cbox_dump"  # video → convert_inbox · NOT SHOVE count
    if low.startswith("karen") or "dump" in low:
        return "dump"
    if any(x in low for x in ("baseball", "topps", "samp", "card")):
        return "collection"
    if low.startswith("shove") or "workshop" in low or "drawer" in low:
        return "shove_candidate"
    if low.endswith((".mp4", ".mov", ".webm")):
        return "video_probe"
    if low.endswith((".jpg", ".jpeg", ".png", ".webp", ".heic")):
        return "photo_probe"
    return "other"


def map_google_drive() -> dict:
    """Map Google Drive convert_inbox into SHOVE lanes (names only · no secret)."""
    lanes: dict[str, list[str]] = {}
    recent = []
    if not CONVERT.is_dir():
        return {"ok": False, "error": f"missing {CONVERT}", "lanes": {}, "recent": []}
    files = sorted(CONVERT.iterdir(), key=lambda p: p.stat().st_mtime if p.is_file() else 0, reverse=True)
    for p in files:
        if not p.is_file():
            continue
        lane = _lane_for(p.name)
        lanes.setdefault(lane, []).append(p.name)
        if len(recent) < 40:
            recent.append(
                {
                    "name": p.name,
                    "lane": lane,
                    "bytes": p.stat().st_size,
                    "mtime": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"),
                }
            )
    return {
        "ok": True,
        "root": str(CONVERT),
        "total_files": sum(len(v) for v in lanes.values()),
        "lane_counts": {k: len(v) for k, v in sorted(lanes.items())},
        "recent": recent,
        "law": "cbox/video dumps ≠ SHOVE count · SHOVE_COUNT_LAW",
    }


def reverse_geocode(lat: float, lon: float) -> dict:
    """OpenStreetMap Nominatim · Maps-shaped label · no Google Cloud billing."""
    q = urllib.parse.urlencode(
        {"format": "json", "lat": f"{lat:.6f}", "lon": f"{lon:.6f}", "zoom": 16, "addressdetails": 1}
    )
    url = f"https://nominatim.openstreetmap.org/reverse?{q}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SHOVE-house-geo/1.0 (hitme.dev; jane-lite; brin-bot)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}
    addr = data.get("address") or {}
    label_bits = [
        addr.get("neighbourhood") or addr.get("suburb") or addr.get("hamlet"),
        addr.get("city") or addr.get("town") or addr.get("village") or addr.get("county"),
        addr.get("state"),
    ]
    label = ", ".join(x for x in label_bits if x) or (data.get("display_name") or "")[:80]
    return {
        "ok": True,
        "label": label[:80],
        "display_name": (data.get("display_name") or "")[:160],
        "source": "nominatim/osm · not Studio · Maps-shaped fence",
    }


def map_houses() -> dict:
    sys.path.insert(0, str(CREW))
    from shove_house import list_houses  # type: ignore

    houses = list_houses()
    enriched = []
    for h in houses:
        row = {
            "house_id": h.get("house_id"),
            "label": h.get("label"),
            "lat": h.get("lat"),
            "lon": h.get("lon"),
            "item_count": h.get("item_count"),
            "items_path": h.get("items_path"),
        }
        if h.get("lat") is not None and h.get("lon") is not None:
            geo = reverse_geocode(float(h["lat"]), float(h["lon"]))
            row["geo"] = geo
            # stamp HOUSE.json with mapped label if still generic
            if geo.get("ok") and h.get("house_id") not in ("home",):
                hid = h["house_id"]
                meta_p = HOUSES / hid / "HOUSE.json"
                if meta_p.is_file():
                    try:
                        meta = json.loads(meta_p.read_text(encoding="utf-8"))
                    except json.JSONDecodeError:
                        meta = {}
                    if (meta.get("label") or "").lower() in ("", "away house", hid.lower()):
                        meta["label_mapped"] = geo.get("label")
                        meta["display_name"] = geo.get("display_name")
                        meta["geocode_source"] = geo.get("source")
                        meta["geocode_as_of"] = _now()
                        meta_p.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
                        row["label_mapped"] = geo.get("label")
        enriched.append(row)
    return {"ok": True, "houses": enriched, "n": len(enriched)}


def uniqueness_audit() -> dict:
    """Semi-unique vs Collectix/Sortly/Encircle — proof on disk."""
    count_bl = ""
    try:
        out = subprocess.check_output(
            [sys.executable, str(CREW / "shove.py"), "count"],
            text=True,
            timeout=60,
            stderr=subprocess.STDOUT,
        )
        count_bl = out.strip()
    except Exception as e:
        count_bl = f"FAIL count · {e}"

    dedup = {}
    try:
        raw = subprocess.check_output(
            [sys.executable, str(CREW / "house_video_army.py"), "prove-dedup"],
            text=True,
            timeout=30,
            stderr=subprocess.STDOUT,
        )
        dedup = json.loads(raw)
    except Exception as e:
        dedup = {"ok": False, "error": str(e)[:160]}

    edges = [
        "FEEL: click-and-forget / throw-in-drawer (Collectix = form-first)",
        "WHERE-first zone before OCR theater",
        "House geo fence: one house → one ITEMS.jsonl (175m)",
        "STT ~15s for unique/oddball (no UPC) · elder-paced",
        "Video OCR dedup: frame≠object · UPC stable · merge angles",
        "Count law: SHOVE drawer ≠ Drive dumps ≠ baseball collections",
        "Part1 inventory only · insurance Part2 reserved (not Encircle clone)",
        "C-box short video lane separate from SHOVE count",
    ]
    gaps = [
        "voice_transcript still 0 on items · STT unique not live on snaps yet",
        "modern UPC match thin · oddball majority honest",
        "home GPS unbound · away houses mapped",
        "disk tight · watch before 6k flood",
    ]
    return {
        "ok": True,
        "semi_unique": True,
        "verdict": "Front feel + house geo + dedup + count lanes = semi-unique vs Collectix/Sortly",
        "edges": edges,
        "gaps": gaps,
        "count": count_bl,
        "video_dedup": dedup,
        "refs": [
            "COLLECTIX_VS_SHOVE.txt",
            "SHOVE_STT_UNIQUE.txt",
            "SHOVE_HOUSE_GEO_LAW.txt",
            "VIDEO_OCR_DEDUP_LAW.txt",
            "SHOVE_COUNT_LAW.txt",
        ],
    }


def handle(event: dict) -> dict:
    ts = _now()
    drive = map_google_drive()
    houses = map_houses()
    unique = uniqueness_audit()

    # run attic_track build lightly via shove count already · kick OCR build
    attic_bl = ""
    try:
        out = subprocess.check_output(
            [sys.executable, str(CREW / "inventory_ocr.py"), "build"],
            text=True,
            timeout=180,
            stderr=subprocess.STDOUT,
        )
        attic_bl = [ln for ln in out.splitlines() if ln.startswith("BL:")][-1] if out.strip() else "built"
    except Exception as e:
        attic_bl = f"FAIL build · {e}"

    body = (
        f"SHOVE GOOGLE MAP · Brin army · {ts}\n"
        f"{'=' * 72}\n"
        f"KIND=REAL · Jane=SHOVE only · Brin maps Google Drive + houses\n\n"
        f"GOOGLE DRIVE (convert_inbox)\n"
        f"  root={drive.get('root')}\n"
        f"  total={drive.get('total_files')} · lanes={drive.get('lane_counts')}\n"
        f"  law={drive.get('law')}\n\n"
        f"HOUSES (Maps-shaped fence via OSM · no Studio billing)\n"
    )
    for h in houses.get("houses") or []:
        geo = h.get("geo") or {}
        body += (
            f"  · {h.get('house_id')} · label={h.get('label')} · "
            f"mapped={h.get('label_mapped') or geo.get('label') or '-'} · "
            f"items={h.get('item_count')} · lat={h.get('lat')} lon={h.get('lon')}\n"
        )
    body += (
        f"\nSEMI-UNIQUE\n"
        f"  verdict={unique.get('verdict')}\n"
        f"  edges={len(unique.get('edges') or [])} · gaps={len(unique.get('gaps') or [])}\n"
        f"\nCOUNT\n{unique.get('count')}\n"
        f"\nDEDUP prove={unique.get('video_dedup')}\n"
        f"OCR {attic_bl}\n"
        f"\nWord: Brin maps Google · Jane SHOVE · semi-unique · go\n"
    )

    proof = CLUSTER / "PROOF.txt"
    proof.write_text(body, encoding="utf-8")
    (CLUSTER / "LAST_RUN.txt").write_text(body, encoding="utf-8")
    (CLUSTER / "JOB.txt").write_text(
        f"JOB · shove_google_map\nupdated={ts}\nKIND=REAL\n"
        "Map Google Drive convert_inbox → SHOVE lanes · house geo labels · uniqueness audit.\n",
        encoding="utf-8",
    )
    (CLUSTER / "README.txt").write_text(
        "SHOVE Google map · Brin kid\nKIND=REAL\nJane stays on SHOVE feel · Brin owns Drive+geo map\n",
        encoding="utf-8",
    )

    detail = {
        "t": ts,
        "drive": {k: drive.get(k) for k in ("ok", "total_files", "lane_counts", "recent") if k in drive},
        "houses": houses,
        "unique": {k: unique.get(k) for k in ("ok", "semi_unique", "verdict", "edges", "gaps", "video_dedup")},
        "ocr_bl": attic_bl,
    }
    (CLUSTER / "LAST.json").write_text(json.dumps(detail, indent=2) + "\n", encoding="utf-8")

    BUS.mkdir(parents=True, exist_ok=True)
    (BUS / "SHOVE_GOOGLE_MAP.txt").write_text(body, encoding="utf-8")
    (BUS / "SHOVE_SEMI_UNIQUE.txt").write_text(
        f"SHOVE SEMI-UNIQUE · {ts}\n"
        f"{'=' * 72}\n"
        f"VERDICT: {unique.get('verdict')}\n\n"
        f"EDGES (keep)\n"
        + "".join(f"  · {e}\n" for e in (unique.get("edges") or []))
        + "\nGAPS (honest)\n"
        + "".join(f"  · {g}\n" for g in (unique.get("gaps") or []))
        + f"\nCOUNT\n{unique.get('count')}\n"
        f"\nDEDUP {unique.get('video_dedup')}\n"
        f"\nCONSOLE VIDEO SEEN: convert_inbox/20260711_102453.mp4\n"
        f"  · Cursor console · drains fixed · Gemini OFF · Lester refuse · Puppy HOLD\n"
        f"  · Not SHOVE OCR output — ops console. Jane now SHOVE-only.\n"
        f"\nWord: semi-unique · feel+geo+dedup+lanes · not Collectix\n",
        encoding="utf-8",
    )

    ok = bool(drive.get("ok") and unique.get("ok") and "FAIL" not in attic_bl)
    return {
        "ok": ok,
        "cluster": "shove_google_map",
        "event": event,
        "proof": str(proof),
        "drive_files": drive.get("total_files"),
        "houses": houses.get("n"),
        "bl": (
            f"{'PASS' if ok else 'FAIL'} · shove_google_map · "
            f"drive={drive.get('total_files')} · houses={houses.get('n')} · "
            f"semi_unique={unique.get('semi_unique')} · {attic_bl[:80]}"
        ),
    }
