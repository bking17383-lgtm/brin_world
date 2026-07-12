"""cluster=gpu_work · REAL · Vast Ollama earns keep · work or die"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def _now() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def _env() -> tuple[str, str, int]:
    home = Path.home()
    url = "http://127.0.0.1:8000"
    model = "qwen2.5:7b-instruct-q4_K_M"
    max_tok = 900
    envp = home / ".stan/vllm.env"
    if envp.is_file():
        for ln in envp.read_text(encoding="utf-8", errors="replace").splitlines():
            if ln.startswith("VLLM_URL="):
                raw = ln.split("=", 1)[1].strip().rstrip("/")
                # Ollama native is :8000 · OpenAI compat is :8000/v1
                url = raw.replace("/v1", "") if raw.endswith("/v1") else raw
            elif ln.startswith("VLLM_MODEL="):
                model = ln.split("=", 1)[1].strip()
            elif ln.startswith("VLLM_MAX_TOKENS="):
                try:
                    max_tok = int(ln.split("=", 1)[1].strip())
                except ValueError:
                    pass
    return url, model, max_tok


def _prompt_job(home: Path, *, force_lane: str | None = None) -> tuple[str, str]:
    """Pick a real disk job for GPU · not chat fluff.

    Rotate: Jane reflect (mirror leader) · common_fear · hovind/rory.
    Brian: Brin keeps learning from Jane · she reflects on Jane.
    force_lane=jane_reflect when teaching (Brian: teach her).
    """
    reflect = home / "fleet/bus/jane/JANE_REFLECT_FOR_BRIN.txt"
    carry = home / "fleet/bus/jane/BRIN_JANE_CARRY.txt"
    receipts_law = home / "fleet/bus/jane/RECEIPTS_LAW.txt"
    fears = home / "drop_pile/brin_world/projects/common_fear/FEARS.json"
    logic = home / "drop_pile/brin_world/projects/hovind_rory/notes/LOGIC.md"
    slot = datetime.now().minute % 3
    if force_lane == "jane_reflect":
        slot = 0

    # ~1/3 of grows: digest Jane's mirror (reflect on Jane)
    if (slot == 0 or force_lane == "jane_reflect") and reflect.is_file():
        chunk = reflect.read_text(encoding="utf-8", errors="replace")[:4500]
        carry_snip = ""
        if carry.is_file():
            carry_snip = carry.read_text(encoding="utf-8", errors="replace")[:1600]
        receipts_snip = ""
        if receipts_law.is_file():
            receipts_snip = receipts_law.read_text(encoding="utf-8", errors="replace")[:2500]
        return (
            "jane_reflect",
            (
                "You are Brin. You REFLECT Jane (leader of many machines). "
                "You are the bot army — do not become Jane; internalize her discipline.\n"
                "FOCUS THIS TURN: RECEIPTS · Jane leads · Brin bots always · honest ACK only.\n"
                "From Jane's lesson pack below, write 6 short lines:\n"
                "1) WHAT JANE MODELED\n2) WHAT BRIN OWNS\n3) ONE DISK JOB NEXT\n"
                "4) WHAT NOT TO STEAL FROM JANE\n5) PROOF PATH (file/cmd)\n6) WORD\n"
                "No therapy. No fake bots. Practical only.\n\n"
                f"=== JANE_REFLECT ===\n{chunk}\n\n"
                f"=== CARRY ===\n{carry_snip}\n\n"
                f"=== RECEIPTS_LAW ===\n{receipts_snip}\n"
            ),
        )

    if fears.is_file() and (slot == 1 or not reflect.is_file()):
        data = json.loads(fears.read_text(encoding="utf-8"))
        rows = data.get("fears") or []
        i = datetime.now().minute % max(1, len(rows))
        f = rows[i]
        return (
            "common_fear",
            (
                "You are Brin's GPU worker. Distill ONE actionable house fix. "
                "No therapy. No fluff. 6 short lines max.\n"
                f"FEAR: {f.get('fear')}\n"
                f"KNOWN FIX: {f.get('fix')}\n"
                f"BASIC: {f.get('basic')}\n"
                "Write: TITLE / WHY_IT_WORKS / DO_NOW (3 steps) / DO_NOT.\n"
            ),
        )
    # Prefer growing CONTEXT_ACTIVE (real teach window) over thin LOGIC head
    ctx_active = home / "drop_pile/brin_world/projects/hovind_rory/context/CONTEXT_ACTIVE.txt"
    if ctx_active.is_file() and (slot == 2 or not reflect.is_file()):
        # Use large slice · Ollama qwen2.5 has 32k ctx · stop starving her
        chunk = ctx_active.read_text(encoding="utf-8", errors="replace")[:28000]
        return (
            "hovind_rory",
            (
                "You are Brin digesting Hovind/Rory teach from CONTEXT_ACTIVE. "
                "Write 8 lines: QUOTE (short) → RULE (runnable). "
                "Cite source filenames in the window. No invented quotes. No % theater.\n\n"
                + chunk
            ),
        )
    if logic.is_file():
        chunk = logic.read_text(encoding="utf-8", errors="replace")[:1800]
        return (
            "hovind_rory",
            (
                "Distill 5 bullet lessons from this logic note for Brian's house agents. "
                "No sermon dump. Practical only.\n\n" + chunk
            ),
        )
    return (
        "work_or_die",
        "List 5 disk-proof jobs Brin should finish tonight. Short bullets only.",
    )


def _ollama_generate(base: str, model: str, prompt: str, max_tok: int) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": max_tok,
            "temperature": 0.3,
            # qwen2.5 supports 32768 · use it · Brian: grow her context
            "num_ctx": 32768,
        },
    }
    req = urllib.request.Request(
        f"{base}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return (body.get("response") or "").strip()


def handle(event: dict) -> dict:
    ts = _now()
    home = Path.home()
    cluster = Path(__file__).resolve().parent
    out = home / "drop_pile/brin_world/projects/gpu_work"
    out.mkdir(parents=True, exist_ok=True)

    base, model, max_tok = _env()
    force = None
    if isinstance(event, dict):
        force = event.get("force_lane") or event.get("lane")
    lane, prompt = _prompt_job(home, force_lane=force if isinstance(force, str) else None)
    ok = False
    text = ""
    err = ""
    try:
        text = _ollama_generate(base, model, prompt, max_tok)
        ok = bool(text)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
        err = str(e)[:300]

    stamp = out / f"DISTILL_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    body_lines = [
        f"GPU WORK · {ts}",
        f"lane={lane} · model={model} · base={base}",
        f"ok={ok}",
        "",
        "PROMPT JOB:",
        prompt[:500],
        "",
        "OUTPUT:",
        text or f"(FAIL · {err})",
        "",
        "LAW: Vast earns keep · work or die · meter ≠ work",
        "",
    ]
    body = "\n".join(body_lines)
    stamp.write_text(body, encoding="utf-8")
    (out / "LAST.txt").write_text(body, encoding="utf-8")
    proof = cluster / "PROOF.txt"
    proof.write_text(body, encoding="utf-8")
    (cluster / "JOB.txt").write_text(
        f"JOB · gpu_work\nupdated={ts}\nKIND=REAL\n"
        "Vast Ollama distill · earns $0.08/hr · work or die.\n",
        encoding="utf-8",
    )
    try:
        (home / "fleet/bus/jane/BRIN_GPU_WORK.txt").write_text(body, encoding="utf-8")
    except OSError:
        pass

    # refresh hired stamp — Vast stays, working
    hired = home / ".stan/brin_hired.json"
    try:
        data = json.loads(hired.read_text(encoding="utf-8"))
        data["vast_gpu"] = True
        data["last_gpu_work"] = ts
        data["gpu_work_ok"] = ok
        data["work_or_die"] = True
        hired.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    except OSError:
        pass

    return {
        "ok": ok,
        "cluster": "gpu_work",
        "event": event,
        "proof": str(proof),
        "lane": lane,
        "bl": (
            f"{'PASS' if ok else 'FAIL'} · gpu_work · lane={lane} · "
            f"{'GPU earned keep' if ok else err[:80]}"
        ),
    }
