#!/usr/bin/env python3
"""SHOVE hygiene reporter · JILL JOB · stdlib only.

Complete this file per ~/fleet/bus/jane/JILL_JOB.txt
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
ITEMS = HOME / "drop_pile/brin_world/projects/attic_track/ITEMS.jsonl"
INDEX = HOME / "drop_pile/drawer_index/INDEX.jsonl"
OUT = HOME / "drop_pile/brin_world/projects/attic_track/jill"
REPORT = OUT / "HYGIENE_REPORT.txt"
JUNK = OUT / "JUNK_CANDIDATES.jsonl"
BUS_DONE = HOME / "fleet/bus/jane/JILL_DONE_HYGIENE.txt"


def now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def load_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        print(f"NEED MORE INFO · missing {path}")
        raise SystemExit(2)
    rows = []
    for line in path.open(encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def is_junk(row: dict) -> bool:
    # TODO(Jill): implement rules from JILL_JOB.txt
    # ocr_chars < 8 · Screenshot/screen in name · unlabeled/karen in where
    raise NotImplementedError("Jill: implement is_junk")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    items = load_jsonl(ITEMS)
    index = load_jsonl(INDEX)  # available for cross-check

    # TODO(Jill):
    # 1) count by where + kind
    # 2) find junk + dups
    # 3) write REPORT + JUNK
    # 4) stamp BUS_DONE
    print("JILL: implement shove_hygiene.py per JILL_JOB.txt")
    print(f"items_loaded={len(items)} index_loaded={len(index)}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
