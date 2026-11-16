"""Constants shared across modules."""

BASE_URL = "https://fragment.com"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36"

# Gift attributes the site can filter by.
ATTRIBUTES = ("Model", "Backdrop", "Symbol")

# CLI mode -> values of the site's `filter` parameter.
MODES = {
    "buy": ["sale"],
    "auction": ["auction"],
    "all": ["sale", "auction"],
    "sold": ["sold"],
}

SORTS = ("price_asc", "price_desc", "listed", "ending")

# The site stops paginating after roughly this many items per query.
SITE_RESULT_CAP = 1200
