"""Money helpers. Every amount is a Decimal."""

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
ZERO = Decimal("0.00")


def round_money(amount):
    """Round to whole cents, half up. Each invoice line is rounded once."""
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)
