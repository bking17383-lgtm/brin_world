"""cluster=jane_email_poll_jane_hitme_dev_write_mai · brin6.0 · team stack worker"""
def handle(ctx):
    from pathlib import Path
    from datetime import datetime, timezone
    p = Path(__file__).resolve().parent / "PROOF.txt"
    msg = f"PASS · {ctx.get('cluster')} · {datetime.now(timezone.utc).astimezone().isoformat(timespec='seconds')}\njob={ctx.get('job','')}\n"
    p.write_text(msg, encoding="utf-8")
    return {"ok": True, "proof": str(p), "bl": msg.strip()}
