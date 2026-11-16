# fragment.com gifts scanner

Швидкий сканер подарунків на [fragment.com/gifts](https://fragment.com/gifts): фільтр за кольором фону, моделлю, символом, колекцією та ціною, результат одразу в консолі.

Один файл, залежності прописані в ньому (PEP 723), потрібен лише [uv](https://docs.astral.sh/uv/).

```bash
uv run fragment_gifts.py -b black --max 40
```

Ту саму довідку, що нижче, виводить команда:

```bash
uv run fragment_gifts.py help
```

## Довідка

```text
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

```
