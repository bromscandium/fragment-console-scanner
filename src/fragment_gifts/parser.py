"""Parsing of fragment.com HTML pages."""

import html
import re

from fragment_gifts.config import BASE_URL
from fragment_gifts.models import Gift

_ITEM_RE = re.compile(r'<a href="/gift/([a-z0-9]+)-(\d+)[^"]*" class="tm-grid-item">(.*?)</a>', re.S)
_NAME_RE = re.compile(r'class="item-name">([^<]*)<')
_PRICE_RE = re.compile(r'tm-grid-item-value tm-value[^>]*>([^<]*)<')
_TAG_RE = re.compile(r"<[^>]+>")
_OFFSET_RE = re.compile(r'data-next-offset="([^"]+)"')
_API_RE = re.compile(r"api\?hash=[0-9a-f]+")
_COLLECTION_RE = re.compile(r'href="/gifts/([a-z0-9]+)"')
_ATTR_ITEM_RE = re.compile(
    r'js-attribute-item" data-keywords="[^"]*" data-value="([^"]*)">.*?tm-main-filters-count">([^<]*)<', re.S)


def _status(text: str) -> str:
    if "On auction" in text:
        return "auction"
    if "Available" in text:
        return "available"  # auction without bids: only "Place bid"
    if "For sale" in text:
        return "buy now"
    if "Sold" in text:
        return "sold"
    return "not for sale"


def _price(raw: str | None) -> float | None:
    if not raw or not raw.strip():
        return None
    return float(raw.replace(",", ""))


def parse_gifts(body: str) -> list[Gift]:
    """Gift cards from a catalog grid (full page or an API `body` chunk)."""
    gifts = []
    for slug, number, inner in _ITEM_RE.findall(body):
        name = _NAME_RE.search(inner)
        price = _PRICE_RE.search(inner)
        gifts.append(Gift(
            collection=slug,
            name=html.unescape(name.group(1)) if name else slug,
            number=int(number),
            price=_price(price.group(1) if price else None),
            status=_status(_TAG_RE.sub(" ", inner)),
            url=f"{BASE_URL}/gift/{slug}-{number}",
        ))
    return gifts


def next_offset(text: str) -> str | None:
    """Offset for the next page from the "Show more" button, if any."""
    match = _OFFSET_RE.search(text)
    return match.group(1) if match else None


def api_url(page: str) -> str | None:
    """Session-bound API endpoint embedded in the page."""
    match = _API_RE.search(page)
    return f"{BASE_URL}/{match.group(0)}" if match else None


def collection_slugs(page: str) -> list[str]:
    """All collection slugs linked from /gifts."""
    return sorted(set(_COLLECTION_RE.findall(page)))


def attribute_values(page: str, attribute: str) -> dict[str, int]:
    """Values of one attribute (Model/Backdrop/Symbol) in a collection -> item count."""
    start = page.find(f'data-field="attr[{attribute}]"')
    if start < 0:
        return {}
    end = page.find('data-field="attr[', start + 10)
    box = page[start:end if end > 0 else None]
    return {html.unescape(v): int(c.replace(",", "") or 0) for v, c in _ATTR_ITEM_RE.findall(box)}
