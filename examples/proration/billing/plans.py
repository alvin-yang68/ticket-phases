"""The plan catalogue: seat prices and add-on prices for each billing currency."""

from decimal import Decimal

from billing.money import ZERO

# Lowest tier first.
PLANS = ("free", "starter", "team", "business")

# Monthly price for one seat.
SEAT_RATES = {
    ("free", "USD"): Decimal("0.00"),
    ("starter", "USD"): Decimal("8.00"),
    ("team", "USD"): Decimal("15.00"),
    ("business", "USD"): Decimal("27.00"),
    ("free", "EUR"): Decimal("0.00"),
    ("starter", "EUR"): Decimal("7.50"),
    ("team", "EUR"): Decimal("14.00"),
    # ("business", "EUR") has no list price yet. Sales quotes it by hand.
}

# Monthly flat price for one add-on. A plan that includes the add-on has no row.
ADDON_RATES = {
    ("sso", "starter", "USD"): Decimal("40.00"),
    ("sso", "team", "USD"): Decimal("40.00"),
    ("audit_log", "starter", "USD"): Decimal("25.00"),
    ("audit_log", "team", "USD"): Decimal("25.00"),
    ("sso", "starter", "EUR"): Decimal("37.00"),
    ("sso", "team", "EUR"): Decimal("37.00"),
    ("audit_log", "starter", "EUR"): Decimal("23.00"),
    ("audit_log", "team", "EUR"): Decimal("23.00"),
}


def check_plan(plan):
    if plan not in PLANS:
        raise ValueError(f"unknown plan {plan!r}; expected one of {list(PLANS)}")


def seat_rate(plan, currency):
    """Monthly price of one seat on `plan`."""
    return SEAT_RATES.get((plan, currency), ZERO)


def listed_seat_rate(plan, currency):
    """Monthly price of one seat on `plan`. Raises ValueError when no price is listed."""
    rate = SEAT_RATES.get((plan, currency))
    if rate is None:
        raise ValueError(f"no listed seat price for plan {plan!r} in currency {currency!r}")
    return rate


def addon_rate(addon, plan, currency):
    """Monthly price of `addon` on `plan`. An add-on the plan includes costs nothing."""
    return ADDON_RATES.get((addon, plan, currency), ZERO)


def is_upgrade(old_plan, new_plan):
    return PLANS.index(new_plan) > PLANS.index(old_plan)
