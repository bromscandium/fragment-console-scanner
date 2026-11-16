# fragment-console-scanner

[English](README.md) | **Українська**

Швидкий сканер подарунків на [fragment.com/gifts](https://fragment.com/gifts): фільтр за кольором фону, моделлю, символом, колекцією та ціною, результат одразу в консолі.

## Швидкий старт

Потрібен лише [uv](https://docs.astral.sh/uv/). Під час першого запуску він сам поставить Python і залежності.

```bash
git clone https://github.com/bromscandium/fragment-console-scanner.git
cd fragment-console-scanner
uv run fragment-console-scanner -b black --max 40
```

Повна довідка українською (той самий текст, що нижче):

```bash
uv run fragment-console-scanner help uk
```

Коротка довідка argparse:

```bash
uv run fragment-console-scanner -h
```

## Структура проєкту

```text
src/
  cli.py        розбір аргументів, точка входу
  scanner.py    обхід колекцій, пагінація, фільтри, сортування
  client.py     асинхронний HTTP-клієнт, повтори, виявлення rate limit
  parser.py     парсинг HTML сторінок каталогу
  models.py     класи даних Gift і ScanOptions
  output.py     таблиця в консолі, експорт CSV/JSON, прогрес
  config.py     константи (URL, режими, сортування)
  help_text.py  повні тексти довідки (англійська, українська)
```

## Довідка

```text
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

```
