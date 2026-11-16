"""Console table and file export."""

import csv
import json
import sys
from dataclasses import asdict, fields

from fragment_gifts.models import Gift


def print_table(gifts: list[Gift]) -> None:
    if not gifts:
        print("Nothing found.")
        return
    width = max(len(f"{g.name} #{g.number}") for g in gifts)
    for g in gifts:
        price = f"{g.price:g}" if g.price is not None else "-"
        title = f"{g.name} #{g.number}"
        print(f"{price:>8} TON  {title:<{width}}  {g.status:<10}  {g.url}")
    print(f"\nTotal: {len(gifts)}")


def save(gifts: list[Gift], path: str) -> None:
    """Write to .json, otherwise CSV."""
    rows = [asdict(g) for g in gifts]
    with open(path, "w", newline="", encoding="utf-8") as f:
        if path.endswith(".json"):
            json.dump(rows, f, ensure_ascii=False, indent=1)
        else:
            writer = csv.DictWriter(f, fieldnames=[x.name for x in fields(Gift)])
            writer.writeheader()
            writer.writerows(rows)
    print(f"Saved: {path}", file=sys.stderr)


def progress(done: int, total: int) -> None:
    if sys.stderr.isatty():
        end = "\n" if done == total else ""
        print(f"\rscanning: {done}/{total}", end=end, file=sys.stderr)
