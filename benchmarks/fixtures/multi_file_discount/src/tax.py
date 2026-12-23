TAX_RATE_PERCENT = 8


def add_tax(amount_cents: int) -> int:
    """Amount including sales tax, rounded to the nearest cent."""
    return amount_cents + round(amount_cents * TAX_RATE_PERCENT / 100)
