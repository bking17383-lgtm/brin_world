"""cluster=assets_inventory · brin5.0 · runs fleet_scanner"""
from __future__ import annotations
from pathlib import Path
import importlib.util

def handle(event: dict) -> dict:
    root = Path.home() / "jane/brin5/fleet_scanner.py"
    spec = importlib.util.spec_from_file_location("fleet_scanner", root)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(mod)
    report = mod.scan()
    return {"ok": True, "cluster": "assets_inventory", "event": event, "scan": {
        "clusters": report.get("brin5_clusters"),
        "keys_files": report.get("keys", {}).get("env_file_count"),
        "junk": report.get("junk_cluster_names"),
    }}
