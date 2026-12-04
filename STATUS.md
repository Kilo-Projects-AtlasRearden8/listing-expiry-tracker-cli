# STATUS: Listing Expiry Tracker CLI

## What was built

A local-first Python CLI for eBay/Amazon resellers to track active listings,
expiry dates, and relist reminders. No API keys, no marketplace accounts, no
network calls. Data lives in a local JSON file and can be exported to CSV.

Files:
- `tracker.py` — CLI and JSON store (stdlib only: argparse, json, csv,
  datetime, pathlib, uuid)
- `tests/test_tracker.py` — 17 tests covering date logic (`days_until`),
  status computation, add/list/expiring/relist/remove/export, persistence,
  and CSV export
- `conftest.py` — makes `tracker` importable under pytest
- `pyproject.toml` — minimal packaging so the tool can be installed with `pip install .`
  and run as the `tracker` command
- `README.md` — usage with copy-paste commands, credits Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `idea.md` — product decision record (VERDICT: BUILD)
- `.gitignore` — excludes Python/pytest/build cache artifacts
- `STATUS.md` — this file

## How to run

Requires Python 3 (tested with 3.13.5). No installation required:

```bash
python3 tracker.py add --marketplace eBay --title "Vintage NES Console" --sku GAME-001 --price 49.99 --expiry 2026-12-15
python3 tracker.py list
python3 tracker.py expiring --days 7
python3 tracker.py relist <listing-id>
python3 tracker.py export listings.csv
```

Optionally install as a command available everywhere:

```bash
pip install .
tracker add --marketplace eBay --title "Example Item" --expiry 2026-12-31
```

Listings are stored at `~/.listing_expiry_tracker/listings.json`.

## Verification

- `pytest` — 17 passed, 0 failed (offline, temporary files only)
- `pip install .` — builds a wheel successfully; package imports and the
  `tracker` entry point works
- CLI smoke test: add two listings, list, expiring filter, CSV export — all
  produced correct output; expired listings are flagged `expired` automatically
- `tracker.py` imports cleanly and runs as `python3 tracker.py`

## Known gaps

- Default data location is the home directory; no `--data` flag to override it
- Status (active/expired) is computed at read time; no background daemon or
  push/email reminders
- Relist extension is a fixed 30 days unless `--expiry` is given
- Single-module design; fine for current scope, would need splitting if
  commands grow significantly
