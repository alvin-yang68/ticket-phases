# BILL-142 Mid-cycle plan changes with proration

**Type:** Feature. **Reporter:** Product.

## Background

Today a plan change only takes effect at the next renewal. Customers who upgrade want the new plan at once. Support keeps giving manual credits to customers who downgrade.

## What we want

- When a customer changes plan in the middle of a billing period, the change applies immediately.
- An upgrade charges the prorated difference for the rest of the period. A downgrade gives a prorated credit.
- Before they confirm, the customer sees an invoice preview with the exact lines and the total.

## Acceptance criteria

1. Upgrade in the middle of a period: the plan switches at once. The invoice has a credit line for the unused part of the old plan and a charge line for the rest of the period on the new plan.
2. Downgrade in the middle of a period: the same two lines. The total is negative, which means a credit.
3. The preview returns the same lines and the same total as the real change, and it changes nothing.
4. A plan change does not change the number of seats.

## Notes

- Proration is by day.
- Out of scope: changing the number of seats in the middle of a period, and refunds to a card. Credits stay on the account.
