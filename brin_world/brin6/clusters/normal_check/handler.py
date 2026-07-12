"""cluster=normal_check · brin6 · health probe"""
from __future__ import annotations
import importlib.util
from pathlib import Path

def handle(event: dict) -> dict:
    root = Path.home() / "jane/brin6/brin6.py"
    spec = importlib.util.spec_from_file_location("brin6", root)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    out = mod.do_check()
    return {"ok": out.get("ok"), "cluster": "normal_check", "bl": out.get("bl", "")[:300], "proof": out.get("proof")}
