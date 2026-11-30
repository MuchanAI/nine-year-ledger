#!/usr/bin/env python3
"""Aggregate cleaned order tables into one fused ledger file.

Generic template for the Nine-Year Ledger project. It reads one cleaned
``orders.json`` per platform from a data directory, sums each platform
separately (never mixing calibers), groups travel orders into trips,
and writes a single fused JSON file.

Usage:
    python3 aggregate.py --data-dir data --out build/fused-data.json
    python3 aggregate.py --demo        # run on tiny invented sample orders

Input files expected in the data directory (all optional; missing files
are skipped with a warning, never invented):
    shop_a.json, shop_b.json, shop_c.json, food_d.json, travel_e.json

Each order row is a dict with at least:
    order_id, date (YYYY-MM-DD), title, shop, status,
    amount_paid (number or null), amount_shown (number or null),
    is_success (true/false, already mapped from the caliber table).

Caliber rules enforced here (see README Step 0):
  - Paid amounts and shown amounts live in separate columns. They are
    never added together.
  - Missing amounts stay null and are counted separately as "unknown".
  - Dedupe is by order_id only.
"""

import argparse
import json
import os
import sys
from collections import Counter

PLATFORMS = [
    # (file name, display name, caliber note)
    ("shop_a.json", "Shop A (sample)", "amount actually paid"),
    ("shop_b.json", "Shop B (sample)", "amount shown on page"),
    ("shop_c.json", "Shop C (sample)", "amount actually paid"),
    ("food_d.json", "Food D (sample)", "mixed: total / paid / room rate"),
    ("travel_e.json", "Travel E (sample)", "amount shown on page"),
]


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def amount_of(row):
    """Return (paid, shown) as floats-or-None, never inventing a value."""
    def num(v):
        if v is None:
            return None
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    return num(row.get("amount_paid")), num(row.get("amount_shown"))


def summarize(rows, name, caliber):
    """Sum one platform. Paid and shown stay in separate columns."""
    seen = set()
    dupes = 0
    paid_total = 0.0
    shown_total = 0.0
    paid_success = 0.0
    shown_success = 0.0
    success_rows = 0
    unknown_amount = 0
    for r in rows:
        oid = r.get("order_id")
        if oid is not None:
            if oid in seen:
                dupes += 1
                continue
            seen.add(oid)
        paid, shown = amount_of(r)
        if paid is None and shown is None:
            unknown_amount += 1
        if paid is not None:
            paid_total += paid
        if shown is not None:
            shown_total += shown
        if r.get("is_success"):
            success_rows += 1
            if paid is not None:
                paid_success += paid
            if shown is not None:
                shown_success += shown
    return {
        "platform": name,
        "amount_caliber": caliber,
        "total_rows": len(rows),
        "duplicate_rows_skipped": dupes,
        "unknown_amount_rows": unknown_amount,
        "paid_total": round(paid_total, 2),
        "shown_total": round(shown_total, 2),
        "success_rows": success_rows,
        "paid_success_total": round(paid_success, 2),
        "shown_success_total": round(shown_success, 2),
    }


def group_trips(travel_rows, gap_days=7):
    """Group travel orders into trips by time window.

    Orders are sorted by date; a new trip starts when the gap from the
    previous order's date exceeds ``gap_days``. Dates are travel dates
    (check-in / departure day), not payment dates.
    """
    from datetime import date

    def dstr(r):
        return (r.get("travel_date") or r.get("date") or "")[:10]

    dated = [r for r in travel_rows if dstr(r)]
    dated.sort(key=dstr)
    trips = []
    current = []
    prev = None
    for r in dated:
        d = date.fromisoformat(dstr(r))
        if prev is not None and (d - prev).days > gap_days:
            trips.append(current)
            current = []
        current.append(r)
        prev = d
    if current:
        trips.append(current)
    out = []
    for i, group in enumerate(trips, 1):
        paid = sum((amount_of(r)[0] or 0.0) for r in group)
        shown = sum((amount_of(r)[1] or 0.0) for r in group)
        out.append({
            "id": "t%02d" % i,
            "start": dstr(group[0]),
            "end": dstr(group[-1]),
            "orders": len(group),
            "paid_total": round(paid, 2),
            "shown_total": round(shown, 2),
            "cities_sample": sorted({r.get("city", "") for r in group if r.get("city")}),
        })
    return out


def sample_orders():
    """Tiny invented orders so `--demo` runs end to end. All sample."""
    return {
        "shop_a.json": [
            {"order_id": "A-0001", "date": "2026-01-05", "title": "Sample headphones",
             "shop": "Sample Store", "status": "Transaction successful",
             "amount_paid": 45.67, "amount_shown": None, "is_success": True},
            {"order_id": "A-0002", "date": "2026-01-06", "title": "Sample cable",
             "shop": "Sample Store", "status": "Transaction closed",
             "amount_paid": None, "amount_shown": 12.34, "is_success": False},
        ],
        "travel_e.json": [
            {"order_id": "E-0001", "date": "2024-09-02", "travel_date": "2024-09-02",
             "title": "Sample flight to Riverton", "shop": "Sample Air",
             "city": "Riverton", "status": "Trip completed",
             "amount_paid": None, "amount_shown": 123.45, "is_success": True},
            {"order_id": "E-0002", "date": "2024-09-02", "travel_date": "2024-09-02",
             "title": "Sample hotel in Riverton", "shop": "Sample Hotel",
             "city": "Riverton", "status": "Trip completed",
             "amount_paid": None, "amount_shown": 234.56, "is_success": True},
        ],
    }


def main():
    ap = argparse.ArgumentParser(description="Aggregate order tables into fused data.")
    ap.add_argument("--data-dir", default="data", help="Folder with per-platform orders.json files")
    ap.add_argument("--out", default="build/fused-data.json", help="Output JSON path")
    ap.add_argument("--demo", action="store_true", help="Run on tiny invented sample orders")
    args = ap.parse_args()

    if args.demo:
        data = sample_orders()
        rows_by_file = {name: data.get(name, []) for name, _, _ in PLATFORMS}
    else:
        rows_by_file = {}
        for fname, _, _ in PLATFORMS:
            path = os.path.join(args.data_dir, fname)
            if not os.path.exists(path):
                print("warning: missing %s (skipped, not invented)" % path, file=sys.stderr)
                rows_by_file[fname] = []
            else:
                rows_by_file[fname] = load(path)

    platforms = []
    for fname, name, caliber in PLATFORMS:
        platforms.append(summarize(rows_by_file[fname], name, caliber))

    travel_rows = rows_by_file.get("travel_e.json", [])
    fused = {
        "meta": {
            "title": "Nine-Year Ledger (Sample Data)" if args.demo else "Nine-Year Ledger",
            "demo": bool(args.demo),
            "note": "Paid and shown amounts are never added together. See README Step 0.",
        },
        "overview": {
            "platforms": platforms,
            "note": "Each platform keeps its own caliber. No cross-platform money total exists.",
        },
        "trips": {
            "list": group_trips(travel_rows),
            "note": "Trips group travel orders by time window. Package trips stay whole-trip.",
        },
    }

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(fused, f, ensure_ascii=False, indent=2)
    total_rows = sum(p["total_rows"] for p in platforms)
    print("wrote %s (%d rows across %d platforms)" % (args.out, total_rows, len(platforms)))
    for p in platforms:
        print("  %-18s rows=%-4d success=%-4d paid=%-10.2f shown=%-10.2f unknown=%d dupes=%d"
              % (p["platform"], p["total_rows"], p["success_rows"],
                 p["paid_total"], p["shown_total"],
                 p["unknown_amount_rows"], p["duplicate_rows_skipped"]))


if __name__ == "__main__":
    main()
