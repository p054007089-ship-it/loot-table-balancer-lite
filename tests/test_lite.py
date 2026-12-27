#!/usr/bin/env python3
"""Tests for Loot Table Balancer Lite (MIT). Run: python3 -I -m unittest discover -s tests"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "loot_lite.py"
SAMPLE = ROOT / "samples" / "rogue_chest.json"


def run(*a: str) -> tuple[int, str]:
    p = subprocess.run([sys.executable, "-I", "-B", str(CLI), *a], capture_output=True, text=True)
    return p.returncode, p.stdout


class TestLite(unittest.TestCase):
    def test_analyze_sample(self):
        rc, out = run("--json", "analyze", str(SAMPLE))
        d = json.loads(out)
        self.assertEqual(rc, 0)
        self.assertAlmostEqual(sum(r["base_pct"] for r in d["items"]), 100.0, places=2)

    def test_roll_is_deterministic_and_capped(self):
        rc1, o1 = run("--json", "roll", str(SAMPLE), "--rolls", "5000", "--seed", "77")
        rc2, o2 = run("--json", "roll", str(SAMPLE), "--rolls", "5000", "--seed", "77")
        self.assertEqual((rc1, rc2), (0, 0))
        self.assertEqual(o1, o2)
        rc3, o3 = run("--json", "roll", str(SAMPLE), "--rolls", "999999", "--seed", "1")
        self.assertEqual(rc3, 0)
        self.assertEqual(json.loads(o3)["rolls"], 10000)

    def test_rejects_bad_table_and_missing(self):
        self.assertEqual(run("analyze", str(ROOT / "missing.json"))[0], 2)
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.json"
            bad.write_text(json.dumps({"items": [{"id": "a", "weight": -5}]}), encoding="utf-8")
            self.assertEqual(run("analyze", str(bad))[0], 1)

    def test_no_pro_leakage(self):
        src = CLI.read_text(encoding="utf-8")
        for banned in ("optimize_pity", "export_godot", "export_unity", "export_csv", "soft_step", "hard_cap", "LootTableSO", "LootTable.gd"):
            self.assertNotIn(banned, src, banned)
        self.assertEqual({p.name for p in ROOT.glob("*.py")}, {"loot_lite.py"})


if __name__ == "__main__":
    unittest.main()
