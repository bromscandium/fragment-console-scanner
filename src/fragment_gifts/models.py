"""Data classes."""

from dataclasses import dataclass, field


@dataclass
class Gift:
    collection: str
    name: str
    number: int
    price: float | None
    status: str  # buy now | auction | available | sold | not for sale
    url: str


@dataclass
class ScanOptions:
    backdrops: list[str] = field(default_factory=list)
    models: list[str] = field(default_factory=list)
    symbols: list[str] = field(default_factory=list)
    collections: list[str] = field(default_factory=list)  # empty = all collections
    query: str | None = None
    min_price: float | None = None
    max_price: float | None = None
    mode: str = "buy"
    sort: str = "price_asc"
    limit: int | None = None
    concurrency: int = 4

    def attribute_filters(self) -> dict[str, list[str]]:
        return {"Model": self.models, "Backdrop": self.backdrops, "Symbol": self.symbols}
