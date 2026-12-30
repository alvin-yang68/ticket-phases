"""Renewal invoices. A subscription is billed in advance, once for each period."""

from billing.clock import billing_date
from billing.models import Invoice, InvoiceLine
from billing.money import ZERO, round_money
from billing.plans import addon_rate, check_plan, listed_seat_rate, seat_rate


def renewal_is_due(subscription, now):
    """True once the paid period has ended in the customer's billing time zone."""
    return billing_date(subscription.customer, now) >= subscription.period_end


def renewal_invoice(subscription):
    """The invoice for one full period on the subscription's current plan."""
    customer = subscription.customer
    plan = subscription.plan
    invoice = Invoice(customer_id=customer.id, currency=customer.currency)

    seats_amount = round_money(seat_rate(plan, customer.currency) * subscription.seats)
    invoice.lines.append(
        InvoiceLine("seats", f"{subscription.seats} seats on {plan}", seats_amount)
    )
    for addon in subscription.addons:
        amount = round_money(addon_rate(addon, plan, customer.currency))
        invoice.lines.append(InvoiceLine("addon", f"{addon} add-on", amount))
    return invoice


def _full_period_amount(plan, subscription):
    """Seats and add-ons on `plan` for one full period, not yet rounded."""
    currency = subscription.customer.currency
    seats = listed_seat_rate(plan, currency) * subscription.seats
    addons = sum((addon_rate(addon, plan, currency) for addon in subscription.addons), ZERO)
    return seats + addons


def proration_invoice(subscription, new_plan, change_date):
    """Two lines for a plan change on `change_date`: a credit for the unused days on the
    old plan and a charge for the same days on the new plan.

    Each line is its full-period amount times the remaining days over the days in the
    period, rounded once. Remaining days run from `change_date` to `period_end`, so the
    change day is charged on the new plan. Does not change `subscription`.
    """
    check_plan(new_plan)
    start = subscription.period_start
    end = subscription.period_end
    if not start <= change_date < end:
        raise ValueError(
            f"change date {change_date} is outside the paid period; "
            f"expected a date from {start} up to, not including, {end}"
        )
    old_plan = subscription.plan
    seats = subscription.seats
    period_days = (end - start).days
    remaining_days = (end - change_date).days

    def prorated(plan):
        full = _full_period_amount(plan, subscription)
        return full * remaining_days / period_days

    customer = subscription.customer
    invoice = Invoice(customer_id=customer.id, currency=customer.currency)
    credit = ZERO - round_money(prorated(old_plan))
    charge = round_money(prorated(new_plan))
    invoice.lines.append(
        InvoiceLine(
            "proration_credit",
            f"unused {remaining_days} of {period_days} days on {old_plan}, {seats} seats",
            credit,
        )
    )
    invoice.lines.append(
        InvoiceLine(
            "proration_charge",
            f"{remaining_days} of {period_days} days on {new_plan}, {seats} seats",
            charge,
        )
    )
    return invoice
