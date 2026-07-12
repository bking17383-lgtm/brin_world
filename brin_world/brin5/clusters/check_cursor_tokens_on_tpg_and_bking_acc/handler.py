"""cluster=check_cursor_tokens_on_tpg_and_bking_acc · REAL · dual-account Cursor token probe"""
from __future__ import annotations

import json
import os
import ssl
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CLUSTER = "check_cursor_tokens_on_tpg_and_bking_acc"
DEBUG_LOG = Path("/home/bking17383/.cursor/debug-15e48a.log")
SESSION_ID = "15e48a"


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


# #region agent log
def _dlog(hypothesis_id: str, location: str, message: str, data: dict, run_id: str = "token-probe") -> None:
    try:
        payload = {
            "sessionId": SESSION_ID,
            "runId": run_id,
            "hypothesisId": hypothesis_id,
            "location": location,
            "message": message,
            "data": data,
            "timestamp": int(datetime.now(timezone.utc).timestamp() * 1000),
        }
        with DEBUG_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, separators=(",", ":")) + "\n")
    except OSError:
        pass


# #endregion


def _load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    p = Path.home() / ".stan/cursor.env"
    if not p.is_file():
        return env
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def _api_get(url: str, bearer: str) -> tuple[int | str, dict | str | None]:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {bearer}",
            "Content-Type": "application/json",
            "User-Agent": "brin-token-probe/1.0",
        },
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8", "replace")[:400]
        except Exception:
            body = None
        return e.code, body
    except Exception as e:
        return type(e).__name__, str(e)[:200]


def _agent_about() -> dict[str, str]:
    env = os.environ.copy()
    env.pop("CURSOR_API_KEY", None)
    # prefer tpg key for CLI lane
    stan = _load_env()
    if stan.get("CURSOR_API_KEY_TPG"):
        env["CURSOR_API_KEY"] = stan["CURSOR_API_KEY_TPG"]
    try:
        out = subprocess.check_output(
            ["agent", "about"],
            env=env,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=45,
        )
    except Exception as e:
        return {"error": str(e)[:200]}
    email = tier = "?"
    for line in out.splitlines():
        if "User Email" in line:
            email = line.split()[-1]
        if "Subscription Tier" in line:
            tier = line.split()[-1]
    return {"email": email, "tier": tier, "raw_head": " | ".join(out.splitlines()[:8])}


def handle(event: dict) -> dict:
    ts = _now()
    run_id = (event or {}).get("runId") or "token-probe"
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    proof = cluster / "PROOF.txt"
    bus = home / "fleet/bus/jane/TOKEN_PROBE_LATEST.txt"
    auth_path = home / ".config/cursor/auth.json"
    cli_path = home / ".config/cursor/cli-config.json"
    lock_path = home / "fleet/bus/jane/CURSOR_LOCKED"
    throttle_path = home / "fleet/bus/jane/CURSOR_THROTTLE.json"

    # #region agent log
    _dlog("A", "handler.py:entry", "token probe start", {"ts": ts, "auth_exists": auth_path.is_file()}, run_id)
    # #endregion

    stan = _load_env()
    has_tpg_key = bool(stan.get("CURSOR_API_KEY_TPG"))
    has_bking_key = any(k.startswith("CURSOR_API_KEY") and "TPG" not in k and "SPARE" not in k for k in stan)
    has_spare = bool(stan.get("CURSOR_API_KEY_SPARE"))

    auth_info = {}
    if cli_path.is_file():
        try:
            auth_info = (json.loads(cli_path.read_text(encoding="utf-8")).get("authInfo") or {})
        except json.JSONDecodeError:
            auth_info = {}

    # #region agent log
    _dlog(
        "A",
        "handler.py:authInfo",
        "cli-config authInfo email",
        {
            "email": auth_info.get("email"),
            "teamName": auth_info.get("teamName"),
            "userId": auth_info.get("userId"),
        },
        run_id,
    )
    # #endregion

    about = _agent_about()
    # live whoami (source of truth for CLI lane — not stale authInfo)
    whoami: dict = {}
    try:
        env = os.environ.copy()
        env.pop("CURSOR_API_KEY", None)
        if stan.get("CURSOR_API_KEY_TPG"):
            env["CURSOR_API_KEY"] = stan["CURSOR_API_KEY_TPG"]
        raw = subprocess.check_output(
            ["agent", "status", "--format", "json"],
            env=env,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=45,
        )
        whoami = json.loads(raw)
    except Exception as e:
        whoami = {"error": str(e)[:200]}
    live_email = ((whoami.get("userInfo") or {}).get("email") if isinstance(whoami, dict) else None) or about.get("email")
    # #region agent log
    _dlog(
        "D",
        "handler.py:agent_about",
        "CLI agent about + status json",
        {"about": about, "live_email": live_email, "userId": (whoami.get("userInfo") or {}).get("userId") if isinstance(whoami, dict) else None},
        run_id,
    )
    # #endregion

    tpg_usage = None
    tpg_stripe = None
    access = None
    if auth_path.is_file():
        try:
            access = json.loads(auth_path.read_text(encoding="utf-8")).get("accessToken")
        except json.JSONDecodeError:
            access = None

    if access:
        code, body = _api_get("https://api2.cursor.sh/auth/usage-summary", access)
        if code == 200 and isinstance(body, dict):
            tpg_usage = body
        code2, body2 = _api_get("https://api2.cursor.sh/auth/full_stripe_profile", access)
        if code2 == 200 and isinstance(body2, dict):
            tpg_stripe = body2
        # #region agent log
        plan = (tpg_usage or {}).get("individualUsage", {}).get("plan", {}) if tpg_usage else {}
        _dlog(
            "B",
            "handler.py:tpg_usage",
            "TPG usage-summary via accessToken",
            {
                "http": code,
                "membershipType": (tpg_usage or {}).get("membershipType") if tpg_usage else None,
                "used": plan.get("used"),
                "limit": plan.get("limit"),
                "remaining": plan.get("remaining"),
                "totalPercentUsed": plan.get("totalPercentUsed"),
                "autoMsg": (tpg_usage or {}).get("autoModelSelectedDisplayMessage") if tpg_usage else None,
                "individualMembershipType": (tpg_stripe or {}).get("individualMembershipType"),
            },
            run_id,
        )
        # #endregion

    locked = lock_path.is_file()
    lock_txt = lock_path.read_text(encoding="utf-8", errors="replace").strip() if locked else ""
    throttle = {}
    if throttle_path.is_file():
        try:
            throttle = json.loads(throttle_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            throttle = {}

    # #region agent log
    _dlog(
        "C",
        "handler.py:local_guards",
        "CURSOR_LOCKED + throttle",
        {"locked": locked, "lock": lock_txt[:200], "throttle": throttle},
        run_id,
    )
    # #endregion

    # bking probe: no dedicated key on disk → report stale authInfo + lock history
    bking_probe = {
        "authInfo_email": auth_info.get("email"),
        "authInfo_team": auth_info.get("teamName"),
        "has_bking_api_key_on_disk": has_bking_key,
        "cursor_locked": locked,
        "lock_reason": lock_txt,
        "note": "no CURSOR_API_KEY_BKING on box — cannot live-query bking dashboard",
    }
    # #region agent log
    _dlog("E", "handler.py:bking", "bking probe (no live key)", bking_probe, run_id)
    # #endregion

    plan = (tpg_usage or {}).get("individualUsage", {}).get("plan", {}) if tpg_usage else {}
    on_demand = (tpg_usage or {}).get("individualUsage", {}).get("onDemand", {}) if tpg_usage else {}

    auth_email = (auth_info.get("email") or "") or ""
    stale_bking_cache = "bking17383" in auth_email and "tpgoround" in (live_email or "")
    lane_ok = "tpgoround" in (live_email or "") and "Ultra" in (about.get("tier") or "")
    # after agent runs, authInfo is often wiped — treat missing authInfo as OK if live_email is tpg
    split = stale_bking_cache

    lines = [
        f"CURSOR TOKEN PROBE · {ts}",
        "KIND=REAL",
        "law: TOKEN_LAW · tpg primary · agent status json = CLI truth · IDE window may differ",
        "",
        "=== TPG (live accessToken + agent status) ===",
        f"live_email={live_email} about_email={about.get('email')} tier={about.get('tier')}",
        f"CURSOR_API_KEY_TPG={'set' if has_tpg_key else 'MISSING'} spare={'set' if has_spare else 'no'}",
        f"membership={(tpg_usage or {}).get('membershipType')} individual={(tpg_stripe or {}).get('individualMembershipType')}",
        f"plan_used={plan.get('used')} / {plan.get('limit')} remaining={plan.get('remaining')}",
        f"total_pct={plan.get('totalPercentUsed')} auto_pct={plan.get('autoPercentUsed')} api_pct={plan.get('apiPercentUsed')}",
        f"msg_auto={(tpg_usage or {}).get('autoModelSelectedDisplayMessage')}",
        f"msg_api={(tpg_usage or {}).get('namedModelSelectedDisplayMessage')}",
        f"on_demand={on_demand.get('used')} / {on_demand.get('limit')} remaining={on_demand.get('remaining')}",
        f"lane_ok={lane_ok}",
        "",
        "=== BKING / IDE cache ===",
        f"cli_authInfo_email={auth_info.get('email') or '(none — agent wiped; sync after)'} team={auth_info.get('teamName')}",
        f"bking_api_key_on_disk={'YES' if has_bking_key else 'NO'}",
        f"CURSOR_LOCKED={'YES' if locked else 'NO'}",
        f"lock_detail={lock_txt.replace(chr(10), ' · ') if lock_txt else 'n/a'}",
        f"throttle={throttle}",
        "",
        f"STALE_BKING_AUTHINFO={'YES' if split else 'NO'}",
        "",
    ]

    if lane_ok and tpg_usage and plan.get("remaining") is not None and int(plan.get("remaining") or 0) > 0:
        lines.append(
            "BOTTOM LINE: CLI lane=tpg Ultra with headroom · unlock old LOCK if present · "
            "THIS IDE chat only follows Settings account — open NEW chat after Settings → tpgoround"
        )
    elif tpg_usage and plan.get("remaining") is not None and int(plan.get("remaining") or 0) > 0:
        lines.append("BOTTOM LINE: TPG NOT empty · but live_email not tpg — re-bridge / login")
    elif tpg_usage:
        lines.append("BOTTOM LINE: TPG plan remaining=0 · wall on Ultra seat")
    else:
        lines.append("BOTTOM LINE: TPG usage API failed · check auth.json")

    lines.append("BECAUSE: Brian asked bot to check both accounts · proof on disk")
    body = "\n".join(lines) + "\n"

    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · {CLUSTER}\nupdated={ts}\nKIND=REAL\n"
        "Probe tpg usage-summary + agent about · report bking authInfo/lock · stamp TOKEN_PROBE_LATEST.\n",
        encoding="utf-8",
    )
    try:
        bus.parent.mkdir(parents=True, exist_ok=True)
        bus.write_text(body, encoding="utf-8")
    except OSError:
        pass

    # #region agent log
    _dlog(
        "A",
        "handler.py:exit",
        "probe complete",
        {
            "stale_bking_authinfo": split,
            "lane_ok": lane_ok,
            "live_email": live_email,
            "tpg_remaining": plan.get("remaining"),
            "locked": locked,
            "bus": str(bus),
        },
        run_id,
    )
    # #endregion

    # restore authInfo after agent status wiped it during this probe
    try:
        subprocess.run(
            ["bash", str(Path.home() / "jane/cursor_sync_authinfo.sh")],
            check=False,
            capture_output=True,
            timeout=60,
        )
    except Exception:
        pass

    ok = bool(tpg_usage) or about.get("email") not in (None, "?", "")
    return {
        "ok": ok,
        "cluster": CLUSTER,
        "stub": False,
        "split_brain": split,
        "lane_ok": lane_ok,
        "live_email": live_email,
        "tpg_remaining": plan.get("remaining"),
        "proof": str(proof),
        "bl": f"{'PASS' if ok else 'FAIL'} · token dual · lane_ok={lane_ok} · rem={plan.get('remaining')} · {proof}",
    }
