"""Full help texts printed by `fragment-console-scanner help` and `fragment-console-scanner help uk`."""

HELP_EN = """\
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
"""

HELP_UK = """\
fragment-console-scanner: швидкий сканер подарунків на fragment.com/gifts

ЗАПУСК
  uv run fragment-console-scanner [параметри]
  uv run fragment-console-scanner help          довідка англійською
  uv run fragment-console-scanner help uk       ця довідка
  uv run fragment-console-scanner -h            коротка довідка argparse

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
  uv run fragment-console-scanner -b black --max 40

  # 5 найдешевших аукціонів з чорним фоном
  uv run fragment-console-scanner -b black --mode auction -n 5

  # два кольори, ціна 20-60, і купівля, і аукціони
  uv run fragment-console-scanner -b black -b "onyx black" --min 20 --max 60 --mode all

  # конкретна модель у конкретній колекції
  uv run fragment-console-scanner -c lolpop -m "choco pop" -n 10

  # модель + фон + символ
  uv run fragment-console-scanner -c instantramen -m mushroom -b black -s key --mode all

  # зберегти результат
  uv run fragment-console-scanner -b black --max 40 -o black_under40.csv

  # що продали з чорним фоном, найдорожчі
  uv run fragment-console-scanner -b black --mode sold --sort price_desc -n 20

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

HELP = {"en": HELP_EN, "uk": HELP_UK}
