"""Scanning logic: query every collection, paginate, filter and sort."""

import asyncio
import json
import sys
from collections.abc import Callable

from fragment_gifts.client import FragmentClient
from fragment_gifts.config import ATTRIBUTES, MODES, SITE_RESULT_CAP
from fragment_gifts.models import Gift, ScanOptions
from fragment_gifts.parser import api_url, attribute_values, next_offset, parse_gifts


def normalize(values: list[str]) -> list[str]:
    """'onyx black' -> 'Onyx Black' so the first request usually hits the exact name."""
    return [v.title() if v.islower() else v for v in values]


def resolve(wanted: list[str], available: dict[str, int]) -> list[str] | None:
    """Case-insensitive match against a collection's values. None if none of them exist."""
    if not wanted:
        return []
    by_lower = {name.lower(): name for name in available}
    found = [by_lower[w.lower()] for w in wanted if w.lower() in by_lower]
    return found or None


def _attr_fields(filters: dict[str, list[str]]) -> dict[str, str]:
    return {f"attr[{a}]": json.dumps(filters.get(a)) if filters.get(a) else "" for a in ATTRIBUTES}


def _page_params(site_filter: str, opts: ScanOptions, attrs: dict[str, str]) -> dict[str, str]:
    params = {"filter": site_filter, "sort": opts.sort, **{k: v for k, v in attrs.items() if v}}
    if opts.query:
        params["query"] = opts.query
    return params


def past_max_price(gifts: list[Gift], opts: ScanOptions) -> bool:
    """With ascending price sort, stop paginating once we are above --max."""
    if opts.sort != "price_asc" or opts.max_price is None or not gifts:
        return False
    last = gifts[-1].price
    return last is not None and last > opts.max_price


def matches(gift: Gift, opts: ScanOptions) -> bool:
    if opts.min_price is not None and (gift.price is None or gift.price < opts.min_price):
        return False
    if opts.max_price is not None and (gift.price is None or gift.price > opts.max_price):
        return False
    if opts.mode == "buy" and gift.status != "buy now":
        return False
    return True


async def scan_collection(client: FragmentClient, collection: str, site_filter: str,
                          filters: dict[str, list[str]], opts: ScanOptions) -> list[Gift]:
    # First page with filters applied; its sidebar also lists the exact attribute names.
    attrs = _attr_fields(filters)
    page = await client.collection_page(collection, _page_params(site_filter, opts, attrs))

    resolved = {}
    for attribute in ATTRIBUTES:
        values = resolve(filters[attribute], attribute_values(page, attribute))
        if values is None:
            return []  # collection has none of the requested values
        resolved[attribute] = values
    if resolved != filters:  # different spelling: retry with the site's exact names
        attrs = _attr_fields(resolved)
        page = await client.collection_page(collection, _page_params(site_filter, opts, attrs))

    gifts = parse_gifts(page)
    api = api_url(page)
    offset = next_offset(page)
    form = {"type": "gifts", "collection": collection, "sort": opts.sort, "filter": site_filter,
            "view": "", "query": opts.query or "", **attrs}

    while offset and api and not past_max_price(gifts, opts):
        body, foot = await client.load_more(api, form, offset)
        batch = parse_gifts(body)
        if not batch:
            break
        gifts += batch
        offset = next_offset(foot + body)

    if offset and len(gifts) >= SITE_RESULT_CAP and not past_max_price(gifts, opts):
        print(f"! {collection}: site caps results at ~{SITE_RESULT_CAP}, narrow the filters", file=sys.stderr)
    return gifts


def _sorted(gifts: list[Gift], opts: ScanOptions) -> list[Gift]:
    result = sorted(gifts, key=lambda g: (g.price if g.price is not None else float("inf"), g.name, g.number))
    if opts.sort == "price_desc":
        result.reverse()
    return result[: opts.limit] if opts.limit else result


async def scan(opts: ScanOptions, on_progress: Callable[[int, int], None] | None = None) -> list[Gift]:
    filters = {k: normalize(v) for k, v in opts.attribute_filters().items()}
    async with FragmentClient(opts.concurrency) as client:
        collections = opts.collections or await client.collections()
        tasks = [scan_collection(client, c, f, filters, opts) for c in collections for f in MODES[opts.mode]]
        found: list[Gift] = []
        for done, task in enumerate(asyncio.as_completed(tasks), 1):
            found += await task
            if on_progress:
                on_progress(done, len(tasks))

    unique = {(g.collection, g.number): g for g in found if matches(g, opts)}
    return _sorted(list(unique.values()), opts)
