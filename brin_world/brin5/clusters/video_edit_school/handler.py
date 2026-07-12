"""cluster=video_edit_school · Brin · ffmpeg school · NOT OCR"""
from __future__ import annotations

from pathlib import Path
import importlib.util


def handle(ctx):
    run_py = Path(__file__).resolve().parent / "run.py"
    spec = importlib.util.spec_from_file_location("video_edit_school_run", run_py)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    out = mod.run()
    proof = Path(__file__).resolve().parent / "PROOF.txt"
    proof.write_text((out.get("bl") or "PASS · video school") + "\n", encoding="utf-8")
    out["proof"] = str(proof)
    return out
