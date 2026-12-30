"""Renewal invoices. A subscription is billed in advance, once for each period."""

from billing.clock import billing_date
from billing.models import Invoice, InvoiceLine
from billing.money import round_money
from billing.plans import addon_rate, seat_rate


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
