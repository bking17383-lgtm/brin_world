"""cluster=we_need_you_to_make_robots_to_control_ou · REAL Roku ECP · no theater"""
from __future__ import annotations

import sys
from pathlib import Path

# crew on path for roku_ecp
_CREW = Path.home() / "jane" / "crew"
if str(_CREW) not in sys.path:
    sys.path.insert(0, str(_CREW))


def handle(event: dict) -> dict:
    """Run real discover/devices/key — never invent ONLINE idle 1.0.0."""
    from roku_ecp import (
        PERMISSIVE_HINT,
        devices_payload,
        discover,
        keypress,
        launch,
        resolve_target,
    )

    action = (event.get("action") or event.get("cmd") or "devices").strip().lower()
    try:
        if action in ("devices", "status", "run", ""):
            payload = devices_payload(probe_control=False)
            online = [d for d in payload["devices"] if d.get("online")]
            return {
                "ok": True,
                "cluster": "we_need_you_to_make_robots_to_control_ou",
                "theater": False,
                "action": "devices",
                "online_count": len(online),
                "devices": payload["devices"],
                "page": payload.get("page"),
                "note": (
                    "Real ECP wire. Volume often works; nav may need Permissive. "
                    + PERMISSIVE_HINT
                ),
            }
        if action == "discover":
            found = discover(event.get("subnet") or "192.168.1")
            return {
                "ok": True,
                "cluster": "we_need_you_to_make_robots_to_control_ou",
                "theater": False,
                "found": found,
                "count": len(found),
            }
        if action == "key":
            ip = resolve_target(event.get("target"), event.get("ip"))
            return {
                "ok": True,
                "cluster": "we_need_you_to_make_robots_to_control_ou",
                "theater": False,
                **keypress(ip, event.get("key") or "Home"),
            }
        if action == "launch":
            ip = resolve_target(event.get("target"), event.get("ip"))
            app = str(event.get("app_id") or event.get("app") or "837")
            return {
                "ok": True,
                "cluster": "we_need_you_to_make_robots_to_control_ou",
                "theater": False,
                **launch(ip, app),
            }
        return {
            "ok": False,
            "cluster": "we_need_you_to_make_robots_to_control_ou",
            "error": f"unknown action {action!r} · use devices|discover|key|launch",
        }
    except Exception as e:
        return {
            "ok": False,
            "cluster": "we_need_you_to_make_robots_to_control_ou",
            "theater": False,
            "error": str(e)[:240],
            "hint": PERMISSIVE_HINT if "403" in str(e) or "Permissive" in str(e) else "",
        }
