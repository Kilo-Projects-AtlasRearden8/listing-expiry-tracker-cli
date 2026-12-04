# Listing Expiry Tracker CLI

A friendly, local-first command-line tool for eBay and Amazon resellers who want to
keep track of active listings, expiry dates, and relist reminders — without API keys,
marketplace accounts, or anything leaving your computer.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io), practical tools for
resellers, authors, and small businesses, explained plainly and never condescendingly.

---

## The problem

If you sell on eBay or Amazon, your listings don't last forever. A listing can expire
and quietly disappear from search, and with it your sales. It's easy to lose track when
you're juggling dozens of items across two marketplaces.

Most sellers cope with a phone calendar, a spreadsheet, or plain memory. That works
until it doesn't — a listing lapses during a busy week, and you don't notice until the
sales have already stopped. eBay's Seller Hub shows end dates, but it won't nudge you
locally or hand you a shortlist of what needs relisting.

This CLI is built for that exact moment: a list of what's active, what's expiring soon,
and a way to relist with one command.

---

## What it does

- **Add** a listing with marketplace, title, SKU, price, and expiry date.
- **List** your active listings, sorted by soonest expiry first.
- **See** what's expiring within the next N days (default 7).
- **Relist** a listing by ID, extending it 30 days (or to a date you choose).
- **Remove** a listing you no longer need.
- **Export** everything to CSV so you can open it in a spreadsheet.

Everything lives in a local JSON file on your machine. No network calls, no API keys,
no sign-ups. Back up that file like any other important document.

---

## Usage

You only need Python 3 (tested with 3.13). No installation required:

```bash
python3 tracker.py add --marketplace eBay --title "Vintage NES Console" --sku GAME-001 --price 49.99 --expiry 2026-12-15
```

Add another:

```bash
python3 tracker.py add --marketplace Amazon --title "Retro Controller" --sku GAME-002 --expiry 2026-11-20
```

See your active listings, closest-to-expiring first:

```bash
python3 tracker.py list
```

See what's expiring within the next 7 days:

```bash
python3 tracker.py expiring
```

See what's expiring within the next 14 days:

```bash
python3 tracker.py expiring --days 14
```

Relist (extend) a listing by its ID, adding 30 days:

```bash
python3 tracker.py relist <listing-id>
```

Relist with a specific expiry date:

```bash
python3 tracker.py relist <listing-id> --expiry 2026-12-20
```

Remove a listing:

```bash
python3 tracker.py remove <listing-id>
```

Export all listings to CSV:

```bash
python3 tracker.py export listings.csv
```

### Command quick reference

| Command | What it does |
|---------|--------------|
| `add` | Add a new active listing |
| `list` | Show active listings, soonest expiry first |
| `expiring` | Show listings expiring within N days (default 7) |
| `relist` | Extend a listing by ID (+30 days by default) |
| `remove` | Remove a listing by ID |
| `export` | Write all listings to a CSV file |

---

## Where your data lives

Listings are stored locally as JSON at:

```
~/.listing_expiry_tracker/listings.json
```

Nothing is sent anywhere. No API keys, marketplace credentials, or personal data are
collected or required. Back up this file the way you back up your other records.

---

## Running the tests

The project includes tests for the date logic and storage behavior. Run them offline
with pytest:

```bash
pytest
```

You should see all tests pass.

---

## Installing (optional)

If you'd rather install it as a command you can run from anywhere:

```bash
pip install .
```

Then run it with:

```bash
tracker add --marketplace eBay --title "Example Item" --expiry 2026-12-31
```

---

## Credits

Created by **Asdale Dynamics, LLC** (Dylan Asdale, Indiana) — beginner-friendly AI
education, books, and practical tools for resellers, authors, and small businesses.
Hub: https://dylanasdale.github.io

---

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.
