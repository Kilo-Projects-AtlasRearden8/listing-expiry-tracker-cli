"""Tests for the Listing Expiry Tracker.

Covers date logic (days_until, compute_status) and Store behaviours
(add, list, expiring_soon, relist, remove, export_csv) using a
temporary data file so nothing is written to the real home directory.
"""

from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path

import tracker


def test_days_until_future():
    today = date(2026, 11, 1)
    assert tracker.days_until("2026-11-10", today) == 9


def test_days_until_today():
    today = date(2026, 11, 1)
    assert tracker.days_until("2026-11-01", today) == 0


def test_days_until_past():
    today = date(2026, 11, 1)
    assert tracker.days_until("2026-10-25", today) == -7


def test_days_until_crosses_year():
    today = date(2026, 12, 30)
    assert tracker.days_until("2027-01-02", today) == 3


def test_compute_status_active():
    listing = tracker.Listing(id="1", marketplace="eBay", title="Item", expiry_date="2026-12-01")
    assert tracker.compute_status(listing, date(2026, 11, 1)) == "active"


def test_compute_status_expired():
    listing = tracker.Listing(id="1", marketplace="eBay", title="Item", expiry_date="2026-10-01")
    assert tracker.compute_status(listing, date(2026, 11, 1)) == "expired"


def test_compute_status_removed_stays_removed():
    listing = tracker.Listing(id="1", marketplace="eBay", title="Item", expiry_date="2026-12-01", status="removed")
    assert tracker.compute_status(listing, date(2026, 11, 1)) == "removed"


def test_store_add_and_list(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    today = date(2026, 11, 1)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Game A", expiry_date="2026-11-05"))
    store.add(tracker.Listing(id="b", marketplace="Amazon", title="Book B", expiry_date="2026-11-02"))
    active = store.active(today)
    assert len(active) == 2
    assert sorted(l.title for l in active) == ["Book B", "Game A"]


def test_store_expiring_soon(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    today = date(2026, 11, 1)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Soon", expiry_date="2026-11-03"))
    store.add(tracker.Listing(id="b", marketplace="eBay", title="Late", expiry_date="2026-11-20"))
    store.add(tracker.Listing(id="c", marketplace="eBay", title="Expired", expiry_date="2026-10-20"))
    soon = store.expiring_soon(days=7, today=today)
    assert [l.title for l in soon] == ["Soon"]


def test_store_relist(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    today = date(2026, 11, 1)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Item", expiry_date="2026-11-02"))
    relisted = store.relist("a", today=today)
    assert relisted.status == "active"
    assert relisted.expiry_date == "2026-12-01"  # +30 days


def test_store_relist_custom_expiry(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    today = date(2026, 11, 1)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Item", expiry_date="2026-11-02"))
    relisted = store.relist("a", expiry_date="2026-12-25", today=today)
    assert relisted.expiry_date == "2026-12-25"


def test_store_remove(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    today = date(2026, 11, 1)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Item", expiry_date="2026-12-01"))
    removed = store.remove("a")
    assert removed.status == "removed"
    assert store.get("a", today) is None


def test_store_get_missing(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    assert store.get("nope") is None


def test_store_export_csv(tmp_path: Path):
    store = tracker.Store(path=tmp_path / "listings.json")
    today = date(2026, 11, 1)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Game A", sku="SKU1", price="19.99", expiry_date="2026-11-05"))
    out = tmp_path / "out.csv"
    count = store.export_csv(out, today)
    assert count == 1
    text = out.read_text(encoding="utf-8")
    assert "Game A" in text
    assert "SKU1" in text
    assert "19.99" in text
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    assert rows[0]["status"] == "active"
    assert rows[0]["days_until_expiry"] == "4"


def test_persistence_roundtrip(tmp_path: Path):
    path = tmp_path / "listings.json"
    store1 = tracker.Store(path=path)
    today = date(2026, 11, 1)
    store1.add(tracker.Listing(id="a", marketplace="Amazon", title="Book", expiry_date="2026-12-01"))
    store2 = tracker.Store(path=path)
    assert len(store2.all(today)) == 1
    assert store2.get("a", today).title == "Book"


def test_invalid_date_rejected():
    try:
        tracker.parse_date("2026-13-01")
    except ValueError:
        return
    raise AssertionError("invalid date was accepted")


def test_data_file_contains_listings_key(tmp_path: Path):
    path = tmp_path / "listings.json"
    store = tracker.Store(path=path)
    store.add(tracker.Listing(id="a", marketplace="eBay", title="Item", expiry_date="2026-12-01"))
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert "listings" in raw
    assert len(raw["listings"]) == 1
