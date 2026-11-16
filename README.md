# fragment-console-scanner

**English** | [Українська](README.uk.md)

Fast scanner for gifts on [fragment.com/gifts](https://fragment.com/gifts): filter by backdrop color, model, symbol, collection and price, and get the list right in the console.

## Quick start

Requires [uv](https://docs.astral.sh/uv/). It installs Python and dependencies on the first run.

```bash
git clone https://github.com/bromscandium/fragment-console-scanner.git
cd fragment-console-scanner
uv run fragment-console-scanner -b black --max 40
```

Full help (the same text as below):

```bash
uv run fragment-console-scanner help
```

Short argparse help:

```bash
uv run fragment-console-scanner -h
```

## Project layout

```text
src/
  cli.py        argument parsing, entry point
  scanner.py    scan collections, paginate, filter, sort
  client.py     async HTTP client, retries, rate-limit detection
  parser.py     HTML parsing of catalog pages
  models.py     Gift and ScanOptions data classes
  output.py     console table, CSV/JSON export, progress
  config.py     constants (URLs, modes, sorts)
  help_text.py  full help texts (English, Ukrainian)
```

## Help

```text
fragment-console-scanner: fast scanner for gifts on fragment.com/gifts

USAGE
  uv run fragment-console-scanner [options]
  uv run fragment-console-scanner help          this help
  uv run fragment-console-scanner help uk       this help in Ukrainian
  uv run fragment-console-scanner -h            short argparse help

FILTERS (each can be repeated, case-insensitive)
  -b, --backdrop NAME     backdrop color, e.g. Black, "Onyx Black"
  -m, --model NAME        model, e.g. "Choco Pop"
  -s, --symbol NAME       symbol, e.g. Key
  -c, --collection SLUG   collection, e.g. lolpop (default: all collections)
  -q, --query TEXT        same as the site's search box (number, text)
  --min TON               minimum price
  --max TON               maximum price

MODE
  --mode buy              buy right away, "Buy for" button (default)
  --mode auction          auctions ("On auction") and "Available" (bids only)
  --mode all              buy + auction
  --mode sold             sold items

OUTPUT
  --sort price_asc        cheapest first (default); also price_desc, listed, ending
  -n, --limit N           show only the first N
  -o, --out FILE          save to .csv or .json (alias: --csv)
  -j, --concurrency N     parallel requests (default 4)

EXAMPLES
  # everything with a black backdrop up to 40 TON you can buy right away
  uv run fragment-console-scanner -b black --max 40

  # 5 cheapest auctions with a black backdrop
  uv run fragment-console-scanner -b black --mode auction -n 5

  # two colors, price 20-60, both buy now and auctions
  uv run fragment-console-scanner -b black -b "onyx black" --min 20 --max 60 --mode all

  # a specific model in a specific collection
  uv run fragment-console-scanner -c lolpop -m "choco pop" -n 10

  # model + backdrop + symbol
  uv run fragment-console-scanner -c instantramen -m mushroom -b black -s key --mode all

  # save the result
  uv run fragment-console-scanner -b black --max 40 -o black_under40.csv

  # sold items with a black backdrop, most expensive first
  uv run fragment-console-scanner -b black --mode sold --sort price_desc -n 20

STATUSES IN OUTPUT
  buy now     can be bought right away at the shown price
  auction     auction, price = current highest bid
  available   auction with no bids yet, price = minimum bid
  sold        sold, price = sale price

NOTES
  Fragment redirects to its home page for a few minutes if you send too many requests.
  The script then reports the rate limit; wait or lower -j.
  The site returns at most ~1200 items per query; if you hit that, narrow the filters.

```
