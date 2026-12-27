#!/usr/bin/env python3
"""
Loot Table Balancer Lite (MIT) - free, zero-dependency Python 3.9+ seeded loot roller & drop-rate analyzer.

Commands:
  analyze <table.json> [--json]                           check weights and print base drop percentages
  roll    <table.json> [--rolls N] [--seed S] [--json]    run deterministic mulberry32 simulation (up to 10,000 rolls)

Exit codes: 0 ok, 1 validation error, 2 usage/file error.
Single-player RPG drop-rate balancing only (offline single-player balance math, no network calls, zero third-party packages).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from typing import Any

VERSION = "1.0.0"
MAX_ROLLS = 10000


def _imul32(a: int, b: int) -> int:
    return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF


class Mulberry32:
    def __init__(self, seed: int = 42) -> None:
        self.state = int(seed) & 0xFFFFFFFF

    def next_float(self) -> float:
        self.state = (self.state + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.state
        t = _imul32(t ^ (t >> 15), t | 1)
        t = (t ^ ((t + _imul32(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0


def validate_basic(table: dict[str, Any]) -> tuple[list[dict[str, Any]], float, list[str]]:
    errors: list[str] = []
    if not isinstance(table, dict) or not isinstance(table.get("items"), list) or not table["items"]:
        return [], 0.0, ["Table JSON must contain a non-empty `items` array."]
    seen = set()
    valid: list[dict[str, Any]] = []
    total = 0.0
    for i, it in enumerate(table["items"]):
        if not isinstance(it, dict):
            errors.append(f"items[{i}] must be an object.")
            continue
        iid = str(it.get("id", "")).strip()
        if not iid:
            errors.append(f"items[{i}] missing id.")
            continue
        if iid in seen:
            errors.append(f"duplicate id `{iid}`.")
            continue
        seen.add(iid)
        w = it.get("weight", 0)
        if not isinstance(w, (int, float)) or isinstance(w, bool) or not math.isfinite(w) or w < 0:
            errors.append(f"item `{iid}` has invalid weight.")
            continue
        total += float(w)
        valid.append({"id": iid, "name": str(it.get("name", iid)), "rarity": str(it.get("rarity", "Common")), "weight": float(w)})
    if total <= 0:
        errors.append("Total weight must be greater than 0.")
    return valid, total, errors


def cmd_analyze(table: dict[str, Any]) -> tuple[dict[str, Any], int]:
    items, total, errs = validate_basic(table)
    if errs:
        return {"ok": False, "errors": errs}, 1
    rows = [{"id": it["id"], "name": it["name"], "rarity": it["rarity"], "weight": it["weight"], "base_pct": round(it["weight"] / total * 100.0, 4)} for it in items]
    return {"ok": True, "name": table.get("name", "Loot Table"), "total_weight": round(total, 6), "items": rows}, 0


def cmd_roll(table: dict[str, Any], rolls: int, seed: int) -> tuple[dict[str, Any], int]:
    items, total, errs = validate_basic(table)
    if errs:
        return {"ok": False, "errors": errs}, 1
    n = max(1, min(int(rolls), MAX_ROLLS))
    rng = Mulberry32(seed)
    counts = {it["id"]: 0 for it in items}
    pos = [it for it in items if it["weight"] > 0]
    for _ in range(n):
        target = rng.next_float() * total
        acc = 0.0
        picked = pos[-1]
        for it in pos:
            acc += it["weight"]
            if acc > target:
                picked = it
                break
        counts[picked["id"]] += 1
    rows = [{**it, "base_pct": round(it["weight"] / total * 100.0, 4), "hits": counts[it["id"]], "sim_pct": round(counts[it["id"]] / n * 100.0, 4)} for it in items]
    return {"ok": True, "rolls": n, "seed": int(seed) & 0xFFFFFFFF, "total_weight": round(total, 6), "items": rows}, 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    json_mode = "--json" in argv
    rest = [a for a in argv if a != "--json"]
    ap = argparse.ArgumentParser(prog="loot-lite", description="Loot Table Balancer Lite (MIT): seeded roller & analyzer.")
    ap.add_argument("--version", action="version", version=f"loot-lite {VERSION}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("analyze")
    p.add_argument("table_json")
    p = sub.add_parser("roll")
    p.add_argument("table_json")
    p.add_argument("--rolls", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    try:
        args = ap.parse_args(rest)
    except SystemExit as se:
        return int(se.code) if isinstance(se.code, int) else 2
    if not os.path.isfile(args.table_json):
        msg = f"File not found: {args.table_json}"
        print(json.dumps({"ok": False, "error": msg}) if json_mode else f"[FAIL] {msg}")
        return 2
    try:
        with open(args.table_json, "r", encoding="utf-8") as fh:
            table = json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        msg = f"Invalid JSON: {exc}"
        print(json.dumps({"ok": False, "error": msg}) if json_mode else f"[FAIL] {msg}")
        return 2
    res, rc = cmd_analyze(table) if args.cmd == "analyze" else cmd_roll(table, args.rolls, args.seed)
    if json_mode:
        print(json.dumps(res, indent=2))
    elif not res["ok"]:
        for e in res["errors"]:
            print("[ERR] " + e)
    else:
        print(f"total_weight={res['total_weight']}" + (f"  rolls={res['rolls']}  seed={res['seed']}" if "rolls" in res else ""))
        for r in res["items"]:
            extra = f"  sim={r['sim_pct']:>7.3f}%  hits={r['hits']}" if "hits" in r else ""
            print(f"  {r['id']:<16} {r['rarity']:<10} w={r['weight']:<6} base={r['base_pct']:>7.3f}%{extra}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
