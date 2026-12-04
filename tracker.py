"""Listing Expiry Tracker CLI.

Local-first tool for eBay/Amazon resellers to track active listings,
expiry dates, and relist reminders. Stores data in a local JSON file
and exports CSV. No API keys, no accounts, works offline.

Copyright (c) 2026 Asdale Dynamics, LLC
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterable

DEFAULT_DATA_DIR = Path.home() / ".listing_expiry_tracker"
DEFAULT_DATA_FILE = DEFAULT_DATA_DIR / "listings.json"
RELIST_EXTENSION_DAYS = 30
EXPIRING_SOON_DAYS = 7

DATE_FORMAT = "%Y-%m-%d"


class TrackerError(Exception):
    """Raised for user-facing tracker errors."""


@dataclass
class Listing:
    id: str
    marketplace: str
    title: str
    sku: str = ""
    price: str = ""
    added_at: str = field(default_factory=lambda: date.today().strftime(DATE_FORMAT))
    expiry_date: str = ""
    status: str = "active"

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "Listing":
        return Listing(
            id=data.get("id", str(uuid.uuid4())),
            marketplace=str(data.get("marketplace", "")),
            title=str(data.get("title", "")),
            sku=str(data.get("sku", "")),
            price=str(data.get("price", "")),
            added_at=str(data.get("added_at", date.today().strftime(DATE_FORMAT))),
            expiry_date=str(data.get("expiry_date", "")),
            status=str(data.get("status", "active")),
        )


def parse_date(value: str) -> date:
    """Parse a YYYY-MM-DD string into a date."""
    return datetime.strptime(value, DATE_FORMAT).date()


def format_date(d: date) -> str:
    return d.strftime(DATE_FORMAT)


def days_until(expiry_date: str, today: date | None = None) -> int:
    """Return days between today and the expiry date (negative if expired)."""
    if today is None:
        today = date.today()
    return (parse_date(expiry_date) - today).days


def compute_status(listing: Listing, today: date | None = None) -> str:
    """Compute the effective status for a listing given the current date."""
    if listing.status in ("removed",):
        return listing.status
    if today is None:
        today = date.today()
    if days_until(listing.expiry_date, today) < 0:
        return "expired"
    return listing.status


class Store:
    """JSON-backed storage for listings."""

    def __init__(self, path: Path = DEFAULT_DATA_FILE) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._listings: list[Listing] = []
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self._listings = []
            return
        try:
            with self.path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            raise TrackerError(f"cannot read data file {self.path}: {exc}") from exc
        raw = data.get("listings", data) if isinstance(data, dict) else data
        self._listings = [Listing.from_dict(item) for item in raw]

    def save(self) -> None:
        tmp = self.path.with_suffix(".json.tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            json.dump({"listings": [l.to_dict() for l in self._listings]}, fh, indent=2)
        tmp.replace(self.path)

    def add(self, listing: Listing) -> Listing:
        self._listings.append(listing)
        self.save()
        return listing

    def all(self, today: date | None = None) -> list[Listing]:
        return [self._apply_status(l, today) for l in self._listings]

    def active(self, today: date | None = None) -> list[Listing]:
        return [l for l in self.all(today) if l.status == "active"]

    def expiring_soon(self, days: int = EXPIRING_SOON_DAYS, today: date | None = None) -> list[Listing]:
        if today is None:
            today = date.today()
        result = []
        for listing in self._listings:
            status = compute_status(listing, today)
            if status != "active":
                continue
            remaining = days_until(listing.expiry_date, today)
            if 0 <= remaining <= days:
                result.append(self._apply_status(listing, today))
        result.sort(key=lambda l: parse_date(l.expiry_date))
        return result

    def get(self, listing_id: str, today: date | None = None) -> Listing | None:
        for listing in self._listings:
            if listing.id == listing_id:
                return self._apply_status(listing, today)
        return None

    def remove(self, listing_id: str) -> Listing:
        for index, listing in enumerate(self._listings):
            if listing.id == listing_id:
                removed = self._listings.pop(index)
                removed.status = "removed"
                self.save()
                return removed
        raise TrackerError(f"listing not found: {listing_id}")

    def relist(self, listing_id: str, expiry_date: str | None = None, today: date | None = None) -> Listing:
        if today is None:
            today = date.today()
        for listing in self._listings:
            if listing.id == listing_id:
                if expiry_date is None:
                    listing.expiry_date = format_date(today + timedelta(days=RELIST_EXTENSION_DAYS))
                else:
                    parse_date(expiry_date)  # validate
                    listing.expiry_date = expiry_date
                listing.status = "active"
                listing.added_at = format_date(today)
                self.save()
                return self._apply_status(listing, today)
        raise TrackerError(f"listing not found: {listing_id}")

    def export_csv(self, path: Path, today: date | None = None) -> int:
        rows = self.all(today)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["id", "marketplace", "title", "sku", "price", "added_at", "expiry_date", "status", "days_until_expiry"])
            for listing in rows:
                writer.writerow([
                    listing.id,
                    listing.marketplace,
                    listing.title,
                    listing.sku,
                    listing.price,
                    listing.added_at,
                    listing.expiry_date,
                    listing.status,
                    days_until(listing.expiry_date, today),
                ])
        return len(rows)

    def _apply_status(self, listing: Listing, today: date | None = None) -> Listing:
        listing.status = compute_status(listing, today)
        return listing


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tracker",
        description="Track eBay/Amazon listing expiry dates locally.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new active listing")
    p_add.add_argument("--marketplace", required=True, choices=["eBay", "Amazon", "Other"])
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--sku", default="")
    p_add.add_argument("--price", default="")
    p_add.add_argument("--expiry", required=True, help="Expiry date YYYY-MM-DD")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List active listings ordered by expiry")
    p_list.set_defaults(func=cmd_list)

    p_exp = sub.add_parser("expiring", help="Show listings expiring within N days (default 7)")
    p_exp.add_argument("--days", type=int, default=EXPIRING_SOON_DAYS)
    p_exp.set_defaults(func=cmd_expiring)

    p_relist = sub.add_parser("relist", help="Relist (extend) an existing listing by ID")
    p_relist.add_argument("id")
    p_relist.add_argument("--expiry", help="New expiry date YYYY-MM-DD (default: +30 days)")
    p_relist.set_defaults(func=cmd_relist)

    p_remove = sub.add_parser("remove", help="Remove a listing by ID")
    p_remove.add_argument("id")
    p_remove.set_defaults(func=cmd_remove)

    p_export = sub.add_parser("export", help="Export all listings to CSV")
    p_export.add_argument("path")
    p_export.set_defaults(func=cmd_export)

    return parser


def cmd_add(args: argparse.Namespace, store: Store) -> int:
    parse_date(args.expiry)  # validate early
    listing = Listing(
        id=str(uuid.uuid4()),
        marketplace=args.marketplace,
        title=args.title,
        sku=args.sku,
        price=args.price,
        expiry_date=args.expiry,
    )
    store.add(listing)
    print(f"Added {args.marketplace} listing '{args.title}' (id {listing.id}, expires {args.expiry})")
    return 0


def cmd_list(args: argparse.Namespace, store: Store) -> int:
    rows = store.active()
    if not rows:
        print("No active listings.")
        return 0
    print(f"{'ID':<8} {'Marketplace':<10} {'Expiry':<12} {'Days':<6} {'SKU':<12} Title")
    print("-" * 70)
    for listing in rows:
        print(f"{listing.id[:8]:<8} {listing.marketplace:<10} {listing.expiry_date:<12} "
              f"{days_until(listing.expiry_date):<6} {listing.sku:<12} {listing.title}")
    return 0


def cmd_expiring(args: argparse.Namespace, store: Store) -> int:
    rows = store.expiring_soon(days=args.days)
    if not rows:
        print(f"No listings expiring within {args.days} days.")
        return 0
    print(f"Listings expiring within {args.days} days:")
    print(f"{'ID':<8} {'Marketplace':<10} {'Expiry':<12} {'Days':<6} {'SKU':<12} Title")
    print("-" * 70)
    for listing in rows:
        print(f"{listing.id[:8]:<8} {listing.marketplace:<10} {listing.expiry_date:<12} "
              f"{days_until(listing.expiry_date):<6} {listing.sku:<12} {listing.title}")
    return 0


def cmd_relist(args: argparse.Namespace, store: Store) -> int:
    listing = store.relist(args.id, expiry_date=args.expiry)
    print(f"Relisted '{listing.title}' (id {listing.id}, new expiry {listing.expiry_date})")
    return 0


def cmd_remove(args: argparse.Namespace, store: Store) -> int:
    removed = store.remove(args.id)
    print(f"Removed '{removed.title}' (id {removed.id})")
    return 0


def cmd_export(args: argparse.Namespace, store: Store) -> int:
    out_path = Path(args.path)
    count = store.export_csv(out_path)
    print(f"Exported {count} listing(s) to {out_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = Store()
    return args.func(args, store)


if __name__ == "__main__":
    sys.exit(main())
