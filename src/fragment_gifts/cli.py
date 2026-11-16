"""Command line entry point: `fragment-gifts`."""

import argparse
import asyncio
import sys

from fragment_gifts.client import RateLimited
from fragment_gifts.config import MODES, SORTS
from fragment_gifts.help_text import HELP
from fragment_gifts.models import ScanOptions
from fragment_gifts.output import print_table, progress, save
from fragment_gifts.scanner import scan


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="fragment-gifts",
        description="Fast scanner for fragment.com gifts",
        epilog="Full help with examples: fragment-gifts help (Ukrainian: fragment-gifts help uk)",
    )
    p.add_argument("-b", "--backdrop", action="append", default=[], help="backdrop color, e.g. Black (repeatable)")
    p.add_argument("-m", "--model", action="append", default=[], help="model (repeatable)")
    p.add_argument("-s", "--symbol", action="append", default=[], help="symbol (repeatable)")
    p.add_argument("-c", "--collection", action="append", default=[],
                   help="collection slug, e.g. plushpepe (default: all)")
    p.add_argument("-q", "--query", help="same as the site's search box (number, text)")
    p.add_argument("--min", type=float, help="minimum price, TON")
    p.add_argument("--max", type=float, help="maximum price, TON")
    p.add_argument("--mode", choices=MODES, default="buy",
                   help="buy = buy right away (default), auction, all = both, sold")
    p.add_argument("--sort", choices=SORTS, default="price_asc")
    p.add_argument("-n", "--limit", type=int, help="show only the first N")
    p.add_argument("-j", "--concurrency", type=int, default=4, help="parallel requests (default 4)")
    p.add_argument("-o", "--out", "--csv", dest="out", help="save to .csv or .json")
    return p


def options_from_args(args: argparse.Namespace) -> ScanOptions:
    return ScanOptions(
        backdrops=args.backdrop, models=args.model, symbols=args.symbol,
        collections=args.collection, query=args.query,
        min_price=args.min, max_price=args.max,
        mode=args.mode, sort=args.sort, limit=args.limit, concurrency=args.concurrency,
    )


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["help"]:
        print(HELP.get(argv[1] if len(argv) > 1 else "en", HELP["en"]))
        return

    args = build_parser().parse_args(argv)
    try:
        gifts = asyncio.run(scan(options_from_args(args), on_progress=progress))
    except RateLimited:
        sys.exit("Fragment is throttling requests (redirects to the home page). "
                 "Wait a few minutes or lower -j.")
    print_table(gifts)
    if args.out:
        save(gifts, args.out)
