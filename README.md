# Listing Expiry Tracker CLI

A local-first command-line tool for eBay and Amazon resellers who want to
track active listings, expiry dates, and relist reminders without API keys,
accounts, or cloud services.

Data lives in a local JSON file (`~/.listing_expiry_tracker/listings.json`),
and listings can be exported to CSV at any time. Built and maintained by
[Asdale Dynamics, LLC](https://dylanasdale.github.io) — practical, beginner-friendly
tools for resellers, authors, and small businesses.

## Problem

Resellers list dozens of items on eBay and Amazon with 30-day (or longer)
Good 'Til Cancelled listings. When a listing expires, the item disappears from
search and sales stop — often noticed only after revenue has already been lost.
Seller Hub shows end dates, but it does not send local expiry reminders or let
you export a shortlist of what needs relisting. Calendars and memory are the
common workaround, and both fail under volume.

## Usage

Run with Python 3 (no installation required):

```bash
python3 tracker.py add --marketplace eBay --title "Vintage NES Console" --sku GAME-001 --price 49.99 --expiry 2026-12-15
```

```bash
python3 tracker.py add --marketplace Amazon --title "Retro Controller" --sku GAME-002 --expiry 2026-11-20
```

See active listings ordered by soonest expiry:

```bash
python3 tracker.py list
```

Show listings expiring within the next 7 days:

```bash
python3 tracker.py expiring
```

Show listings expiring within the next 14 days:

```bash
python3 tracker.py expiring --days 14
```

Relist (extend) an expired or expiring listing by ID, adding 30 days:

```bash
python3 tracker.py relist <listing-id>
```

Relist with a custom expiry date:

```bash
python3 tracker.py relist <listing-id> --expiry 2026-12-20
```

Remove a listing:

```bash
python3 tracker.py remove <listing-id>
```

Export every listing to CSV:

```bash
python3 tracker.py export listings.csv
```

## Commands

| Command | Purpose |
|---------|---------|
| `add` | Add a new active listing (marketplace, title, expiry, optional SKU/price) |
| `list` | Show active listings sorted by soonest expiry |
| `expiring` | Show active listings expiring within N days (default 7) |
| `relist` | Extend a listing by ID (+30 days by default, or `--expiry`) |
| `remove` | Remove a listing by ID |
| `export` | Write all listings to a CSV file |

## Data

Listings are stored locally as JSON at:

```
~/.listing_expiry_tracker/listings.json
```

No network calls are made. No API keys, marketplace accounts, or personal data
are required or collected. Back up the JSON file like any other local document.

## Tests

Run the test suite offline with pytest:

```bash
pytest
```

Tests cover date arithmetic (`days_until`), status computation, and Store
behaviour (add, list, expiring_soon, relist, remove, CSV export) using
temporary files.

## Credits

Created by **Asdale Dynamics, LLC** (Dylan Asdale, Indiana) — beginner-friendly
AI education, books, and practical tools for resellers, authors, and small
businesses. Hub: https://dylanasdale.github.io

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.
