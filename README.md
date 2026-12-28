# Loot Table Balancer Lite - Seeded Drop-Rate Roller & Analyzer (MIT)

[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen.svg)](LICENSE)
[![Python: 3.9+ stdlib](https://img.shields.io/badge/Python-3.9%2B_zero_deps-blue.svg)](#quick-start)

A lightweight, **zero-dependency** Python 3.9+ CLI for single-player RPG and indie game drop-rate balancing: validate weighted item tables, compute exact base percentages, and run deterministic `mulberry32` simulations (up to 10,000 rolls).

- **Zero network calls, zero third-party packages, offline balance math only.**
- [Pro Studio ($4.99 with code `LAUNCH`, regular $6.99)](https://hocheung5.gumroad.com/l/loot-table-drop-rate-balancer/LAUNCH) adds soft/hard pity timers, exact Markov drought curves (`p50/p90/p99`), 500,000-roll batch CLI, pity optimizer, 6 genre presets, Godot 4 `.tres` / `LootTable.gd`, Unity `LootTableSO.cs` / JSON, CSV export, and an offline HTML studio.

## Quick start

```bash
git clone https://github.com/p054007089-ship-it/loot-table-balancer-lite.git
cd loot-table-balancer-lite

python3 loot_lite.py analyze samples/rogue_chest.json
python3 loot_lite.py roll samples/rogue_chest.json --rolls 10000 --seed 42
python3 -I -m unittest discover -s tests
```

Add `--json` for machine-readable CI output. Exit codes: `0` ok, `1` validation error, `2` usage / file error.

## Lite (MIT) vs Pro Studio

| Capability | Lite (this repo, MIT) | [Pro Studio ($4.99 w/ `LAUNCH`, Reg. $6.99)](https://hocheung5.gumroad.com/l/loot-table-drop-rate-balancer/LAUNCH) |
| :--- | :---: | :---: |
| Base weight validation &amp; percentage breakdown | Included | Included |
| Deterministic seeded roll simulation (up to 10k) | Included | Included (up to 500k) |
| Soft / hard pity timers &amp; exact Markov `p50/p90/p99` curves | - | Included |
| Pity parameter optimizer (`--target-mean`, `--max-p99`) | - | Included |
| 6 genre preset tables + offline HTML studio | - | Included |
| Godot 4 `.tres`/`LootTable.gd`, Unity `LootTableSO.cs`/JSON &amp; CSV | - | Included |

## Honest scope

Single-player game economy balancing only. Godot and Unity exports in Pro follow documented engine specifications and are verified by automated unit tests (not opened inside a live editor binary). AI coding and documentation assistants were used while authoring. MIT licensed.
