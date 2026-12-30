"""Plain data classes. Nothing here reads a clock or a price table."""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Optional

from billing.money import ZERO


@dataclass
class Customer:
    id: str
    currency: str
    # The customer's billing time zone, as a fixed offset from UTC in minutes.
    utc_offset_minutes: int = 0


@dataclass
class PendingChange:
    new_plan: str
    # The day the change takes effect, in the customer's billing time zone.
    effective_on: date


@dataclass
class Subscription:
    customer: Customer
    plan: str
    seats: int
    # The paid period is [period_start, period_end), in the customer's billing time zone.
    period_start: date
    period_end: date
    addons: tuple = ()
    pending_change: Optional[PendingChange] = None


@dataclass
class InvoiceLine:
    # "seats" or "addon" for a renewal; "proration_credit" or "proration_charge" for a
    # mid-period change.
    kind: str
    description: str
    amount: Decimal


@dataclass
class Invoice:
    customer_id: str
    currency: str
    lines: list = field(default_factory=list)

    @property
    def total(self):
        return sum((line.amount for line in self.lines), ZERO)
