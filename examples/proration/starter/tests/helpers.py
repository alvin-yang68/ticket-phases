"""Builders shared by the tests."""

from datetime import date, datetime, timezone

from billing.models import Customer, Subscription


def make_subscription(
    plan="team",
    seats=5,
    currency="USD",
    utc_offset_minutes=0,
    addons=(),
    period_start=date(2027, 3, 1),
    period_end=date(2027, 4, 1),
):
    customer = Customer(id="cus_1", currency=currency, utc_offset_minutes=utc_offset_minutes)
    return Subscription(
        customer=customer,
        plan=plan,
        seats=seats,
        period_start=period_start,
        period_end=period_end,
        addons=addons,
    )


def utc(year, month, day, hour=12, minute=0):
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


def lines_of_kind(invoice, kind):
    return [line for line in invoice.lines if line.kind == kind]
