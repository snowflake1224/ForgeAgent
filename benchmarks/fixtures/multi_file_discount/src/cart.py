from dataclasses import dataclass, field

from src.pricing import apply_discount
from src.tax import add_tax


@dataclass
class Cart:
    items: list[tuple[str, int]] = field(default_factory=list)
    discount_percent: int = 0

    def add(self, name: str, price_cents: int) -> None:
        self.items.append((name, price_cents))

    def subtotal(self) -> int:
        return sum(price for _, price in self.items)

    def total(self) -> int:
        """Subtotal, then the discount, then tax."""
        return add_tax(apply_discount(self.subtotal(), self.discount_percent))
