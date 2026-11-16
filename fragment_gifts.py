#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["httpx>=0.27"]
# ///
"""Швидкий сканер подарунків на fragment.com/gifts. Повна довідка: `uv run fragment_gifts.py help`."""
from __future__ import annotations

HELP = """\
fragment_gifts.py: швидкий сканер подарунків на fragment.com/gifts

ЗАПУСК
  uv run fragment_gifts.py [параметри]
  uv run fragment_gifts.py help          ця довідка
  uv run fragment_gifts.py -h            коротка довідка argparse

ФІЛЬТРИ (кожен можна вказати кілька разів, регістр не важливий)
  -b, --backdrop NAME     колір фону, напр. Black, "Onyx Black"
  -m, --model NAME        модель, напр. "Choco Pop"
  -s, --symbol NAME       символ, напр. Key
  -c, --collection SLUG   колекція, напр. lolpop (за замовч. усі колекції)
  -q, --query TEXT        пошук як у полі пошуку на сайті (номер, текст)
  --min TON               мінімальна ціна
  --max TON               максимальна ціна

РЕЖИМ
  --mode buy              купити одразу, кнопка "Buy for" (за замовч.)
  --mode auction          аукціони ("On auction") і "Available" (лише ставки)
  --mode all              buy + auction
  --mode sold             продані

ВИВІД
  --sort price_asc        від дешевших (за замовч.); також price_desc, listed, ending
  -n, --limit N           показати лише перші N
  -o, --out FILE          зберегти в .csv або .json (синонім: --csv)
  -j, --concurrency N     паралельних запитів (за замовч. 4)

ПРИКЛАДИ
  # усе з чорним фоном до 40 TON, що можна купити одразу
  uv run fragment_gifts.py -b black --max 40

  # 5 найдешевших аукціонів з чорним фоном
  uv run fragment_gifts.py -b black --mode auction -n 5

  # два кольори, ціна 20-60, і купівля, і аукціони
  uv run fragment_gifts.py -b black -b "onyx black" --min 20 --max 60 --mode all

  # конкретна модель у конкретній колекції
  uv run fragment_gifts.py -c lolpop -m "choco pop" -n 10

  # модель + фон + символ
  uv run fragment_gifts.py -c instantramen -m mushroom -b black -s key --mode all

  # зберегти результат
  uv run fragment_gifts.py -b black --max 40 -o black_under40.csv

  # що продали з чорним фоном, найдорожчі
  uv run fragment_gifts.py -b black --mode sold --sort price_desc -n 20

СТАТУСИ У ВИВОДІ
  buy now     можна купити одразу за вказаною ціною
  auction     аукціон, ціна = поточна ставка
  available   аукціон без ставок, ціна = мінімальна ставка
  sold        продано, ціна = за скільки продали

ПРИМІТКИ
  Fragment на кілька хвилин перекидає на головну, якщо запитів забагато.
  Скрипт тоді пише про обмеження; зачекай або зменш -j.
  Сайт віддає максимум ~1200 лотів на один запит; якщо впреш у це, звузь фільтри.
"""

import argparse
import asyncio
import csv
import html
import json
import re
import sys
from dataclasses import asdict, dataclass

import httpx

BASE = "https://fragment.com"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36"
ATTRS = ("Model", "Backdrop", "Symbol")
# Режим -> значення filter на сайті
MODES = {"buy": ["sale"], "auction": ["auction"], "all": ["sale", "auction"], "sold": ["sold"]}


@dataclass
class Gift:
    collection: str
    name: str
    number: int
    price: float | None
    status: str
    url: str


# ---------- парсинг HTML ----------

ITEM_RE = re.compile(r'<a href="/gift/([a-z0-9]+)-(\d+)[^"]*" class="tm-grid-item">(.*?)</a>', re.S)


def parse_gifts(body: str) -> list[Gift]:
    out = []
    for slug, num, inner in ITEM_RE.findall(body):
        name = re.search(r'class="item-name">([^<]*)<', inner)
        price = re.search(r'tm-grid-item-value tm-value[^>]*>([^<]*)<', inner)
        text = re.sub(r"<[^>]+>", " ", inner)
        if "On auction" in text:
            status = "auction"
        elif "Available" in text:
            status = "available"  # аукціон без ставок: тільки Place bid
        elif "For sale" in text:
            status = "buy now"
        elif "Sold" in text:
            status = "sold"
        else:
            status = "not for sale"
        out.append(Gift(
            collection=slug,
            name=html.unescape(name.group(1)) if name else slug,
            number=int(num),
            price=float(price.group(1).replace(",", "")) if price and price.group(1).strip() else None,
            status=status,
            url=f"{BASE}/gift/{slug}-{num}",
        ))
    return out


def next_offset(text: str) -> str | None:
    m = re.search(r'data-next-offset="([^"]+)"', text)
    return m.group(1) if m else None


def attr_values(page: str, attr: str) -> dict[str, int]:
    """Значення атрибута (Model/Backdrop/Symbol) у колекції -> кількість."""
    start = page.find(f'data-field="attr[{attr}]"')
    if start < 0:
        return {}
    end = page.find('data-field="attr[', start + 10)
    box = page[start:end if end > 0 else None]
    vals = re.findall(
        r'js-attribute-item" data-keywords="[^"]*" data-value="([^"]*)">.*?tm-main-filters-count">([^<]*)<', box, re.S)
    return {html.unescape(v): int(c.replace(",", "") or 0) for v, c in vals}


# ---------- HTTP ----------

class RateLimited(Exception):
    pass


class Fragment:
    def __init__(self, concurrency: int):
        self.client = httpx.AsyncClient(headers={"User-Agent": UA}, timeout=30, follow_redirects=True)
        self.sem = asyncio.Semaphore(concurrency)

    async def close(self):
        await self.client.aclose()

    async def _req(self, method: str, url: str, **kw) -> str:
        for attempt in range(5):
            try:
                async with self.sem:
                    r = await self.client.request(method, url, **kw)
                if r.history and r.url.path == "/" and httpx.URL(url).path != "/":
                    # Fragment перекидає на головну, коли обмежує частоту запитів
                    raise RateLimited()
                if r.status_code == 200:
                    return r.text
            except httpx.HTTPError:
                pass
            await asyncio.sleep(1.5 * (attempt + 1))
        return ""

    async def collections(self) -> list[str]:
        page = await self._req("GET", f"{BASE}/gifts")
        return sorted(set(re.findall(r'href="/gifts/([a-z0-9]+)"', page)))

    async def page(self, collection: str, params: dict) -> str:
        return await self._req("GET", f"{BASE}/gifts/{collection}", params=params)

    async def more(self, api: str, form: dict, offset: str) -> tuple[str, str]:
        data = {**form, "offset_id": offset, "method": "searchAuctions"}
        txt = await self._req("POST", api, data=data, headers={"X-Requested-With": "XMLHttpRequest"})
        try:
            res = json.loads(txt)
        except ValueError:
            return "", ""
        return res.get("body", ""), res.get("foot", "")


# ---------- логіка сканування ----------

def resolve(wanted: list[str], available: dict[str, int]) -> list[str] | None:
    """Без урахування регістру: 'black' -> 'Black'. None, якщо жодного немає в колекції."""
    if not wanted:
        return []
    low = {k.lower(): k for k in available}
    found = [low[w.lower()] for w in wanted if w.lower() in low]
    return found or None


async def scan_collection(fr: Fragment, coll: str, filters: dict[str, list[str]], flt: str,
                          args) -> list[Gift]:
    # 1. перша сторінка одразу з фільтрами; список атрибутів на ній показує точні назви
    def build(attr_map):
        attrs = {f"attr[{a}]": json.dumps(v) if v else "" for a, v in attr_map.items()}
        params = {"filter": flt, "sort": args.sort, **{k: v for k, v in attrs.items() if v}}
        if args.query:
            params["query"] = args.query
        return attrs, params

    attrs, params = build(filters)
    page = await fr.page(coll, params)
    resolved = {}
    for a in ATTRS:
        vals = resolve(filters[a], attr_values(page, a))
        if vals is None:
            return []  # у колекції немає потрібного атрибута
        resolved[a] = vals
    if resolved != filters:  # інший регістр, напр. black -> Black: перезапит з точними назвами
        attrs, params = build(resolved)
        page = await fr.page(coll, params)
    api = re.search(r"api\?hash=[0-9a-f]+", page)
    gifts = parse_gifts(page)
    form = {"type": "gifts", "collection": coll, "sort": args.sort, "filter": flt, "view": "",
            "query": args.query or "", **{f"attr[{a}]": attrs[f"attr[{a}]"] for a in ATTRS}}
    off = next_offset(page)

    # 2. пагінація; при сортуванні за ціною зупиняємось, коли вийшли за --max
    while off and api and not stop_early(gifts, args):
        body, foot = await fr.more(f"{BASE}/{api.group(0)}", form, off)
        new = parse_gifts(body)
        if not new:
            break
        gifts += new
        off = next_offset(foot + body)
    if off and len(gifts) >= 1200 and not stop_early(gifts, args):
        print(f"! {coll}: сайт віддає максимум ~1200, звузь фільтри", file=sys.stderr)
    return gifts


def stop_early(gifts: list[Gift], args) -> bool:
    if args.sort != "price_asc" or args.max is None or not gifts:
        return False
    last = gifts[-1].price
    return last is not None and last > args.max


def keep(g: Gift, args) -> bool:
    if args.min is not None and (g.price is None or g.price < args.min):
        return False
    if args.max is not None and (g.price is None or g.price > args.max):
        return False
    if args.mode == "buy" and g.status != "buy now":
        return False
    return True


async def scan(args) -> list[Gift]:
    fr = Fragment(args.concurrency)
    try:
        colls = args.collection or await fr.collections()
        # 'onyx black' -> 'Onyx Black', щоб зазвичай вгадати точну назву з першого запиту
        norm = lambda vs: [v.title() if v.islower() else v for v in vs]
        filters = {"Model": norm(args.model), "Backdrop": norm(args.backdrop), "Symbol": norm(args.symbol)}
        tasks = [scan_collection(fr, c, filters, flt, args) for c in colls for flt in MODES[args.mode]]
        done, results = 0, []
        for fut in asyncio.as_completed(tasks):
            results += await fut
            done += 1
            if sys.stderr.isatty():
                print(f"\rскан: {done}/{len(tasks)}", end="", file=sys.stderr)
        print(file=sys.stderr)
    finally:
        await fr.close()
    uniq = {(g.collection, g.number): g for g in results if keep(g, args)}
    gifts = sorted(uniq.values(), key=lambda g: (g.price if g.price is not None else 1e18, g.name, g.number))
    if args.sort == "price_desc":
        gifts.reverse()
    return gifts[: args.limit] if args.limit else gifts


# ---------- вивід ----------

def print_table(gifts: list[Gift]):
    if not gifts:
        print("Нічого не знайдено.")
        return
    w = max(len(f"{g.name} #{g.number}") for g in gifts)
    for g in gifts:
        price = f"{g.price:g}" if g.price is not None else "-"
        print(f"{price:>8} TON  {g.name + ' #' + str(g.number):<{w}}  {g.status:<10}  {g.url}")
    print(f"\nВсього: {len(gifts)}")


def save(gifts: list[Gift], path: str):
    rows = [asdict(g) for g in gifts]
    with open(path, "w", newline="") as f:
        if path.endswith(".json"):
            json.dump(rows, f, ensure_ascii=False, indent=1)
        else:
            w = csv.DictWriter(f, fieldnames=list(Gift.__dataclass_fields__))
            w.writeheader()
            w.writerows(rows)
    print(f"Збережено: {path}", file=sys.stderr)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Сканер подарунків fragment.com",
                                epilog="Повна довідка з прикладами: uv run fragment_gifts.py help")
    p.add_argument("-b", "--backdrop", action="append", default=[], help="колір фону, напр. Black (можна кілька)")
    p.add_argument("-m", "--model", action="append", default=[], help="модель (можна кілька)")
    p.add_argument("-s", "--symbol", action="append", default=[], help="символ (можна кілька)")
    p.add_argument("-c", "--collection", action="append", default=[], help="slug колекції, напр. plushpepe (за замовч. усі)")
    p.add_argument("-q", "--query", help="пошук за номером/текстом, як у полі пошуку на сайті")
    p.add_argument("--min", type=float, help="мінімальна ціна, TON")
    p.add_argument("--max", type=float, help="максимальна ціна, TON")
    p.add_argument("--mode", choices=MODES, default="buy",
                   help="buy = купити одразу (за замовч.), auction = аукціони, all = обидва, sold = продані")
    p.add_argument("--sort", choices=["price_asc", "price_desc", "listed", "ending"], default="price_asc")
    p.add_argument("-n", "--limit", type=int, help="показати лише перші N")
    p.add_argument("-j", "--concurrency", type=int, default=4, help="паралельних запитів (за замовч. 4)")
    p.add_argument("-o", "--csv", "--out", dest="out", help="зберегти в .csv або .json")
    return p.parse_args(argv)


def main():
    if sys.argv[1:2] in (["help"], ["--help-full"]):
        print(HELP)
        return
    args = parse_args()
    try:
        gifts = asyncio.run(scan(args))
    except RateLimited:
        sys.exit("\nFragment тимчасово обмежив запити (редирект на головну). "
                 "Зачекай кілька хвилин або зменш -j.")
    print_table(gifts)
    if args.out:
        save(gifts, args.out)


if __name__ == "__main__":
    main()
