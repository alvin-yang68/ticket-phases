"""Turning an instant into a calendar date."""

from datetime import timedelta, timezone


def billing_date(customer, instant):
    """The calendar date at `instant` in the customer's billing time zone."""
    if instant.tzinfo is None:
        raise ValueError(f"instant {instant!r} has no time zone; pass an aware datetime")
    zone = timezone(timedelta(minutes=customer.utc_offset_minutes))
    return instant.astimezone(zone).date()
