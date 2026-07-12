"""cluster=roku_home · brin5.5 · pointer to real ECP"""
from __future__ import annotations
import sys
from pathlib import Path
_CREW = Path.home() / "jane" / "crew"
if str(_CREW) not in sys.path:
    sys.path.insert(0, str(_CREW))

def handle(event: dict) -> dict:
    from roku_ecp import devices_payload
    payload = devices_payload(probe_control=False)
    return {
        "ok": True,
        "cluster": "roku_home",
        "theater": False,
        "page": "https://brin.hitme.dev/pages/roku/",
        "devices": payload.get("devices"),
        "note": "Control cluster: we_need_you_to_make_robots_to_control_ou",
    }
