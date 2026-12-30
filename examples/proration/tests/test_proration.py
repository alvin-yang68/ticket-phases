import unittest
from datetime import timedelta
from decimal import Decimal

from billing.invoicing import proration_invoice, renewal_invoice
from billing.money import ZERO
from billing.plans import listed_seat_rate
from tests.helpers import DEFAULT_PERIOD_END, DEFAULT_PERIOD_START, make_subscription

# The default period has 31 days. Remaining days run from the change date to the period end.
CHANGE_DATE = DEFAULT_PERIOD_END - timedelta(days=10)
CHANGE_DATE_3_DAYS_LEFT = DEFAULT_PERIOD_END - timedelta(days=3)
DAY_BEFORE_PERIOD_START = DEFAULT_PERIOD_START - timedelta(days=1)


def line_amounts(invoice):
    return {line.kind: line.amount for line in invoice.lines}


class ProrationShapeTest(unittest.TestCase):
    def test_upgrade_has_a_credit_line_then_a_charge_line(self):
        invoice = proration_invoice(make_subscription(plan="starter"), "team", CHANGE_DATE)
        self.assertEqual(
            [line.kind for line in invoice.lines], ["proration_credit", "proration_charge"]
        )

    def test_both_lines_are_present_even_at_zero(self):
        invoice = proration_invoice(make_subscription(plan="free", seats=3), "free", CHANGE_DATE)
        self.assertEqual(len(invoice.lines), 2)
        self.assertEqual(invoice.total, ZERO)

    def test_upgrade_total_is_positive_and_lines_have_the_right_signs(self):
        subscription = make_subscription(plan="starter", seats=5)
        invoice = proration_invoice(subscription, "team", CHANGE_DATE)
        amounts = line_amounts(invoice)
        self.assertLessEqual(amounts["proration_credit"], ZERO)
        self.assertGreaterEqual(amounts["proration_charge"], ZERO)
        self.assertGreater(invoice.total, ZERO)

    def test_downgrade_total_is_negative_and_lines_have_the_right_signs(self):
        subscription = make_subscription(plan="team", seats=5)
        invoice = proration_invoice(subscription, "starter", CHANGE_DATE)
        amounts = line_amounts(invoice)
        self.assertLessEqual(amounts["proration_credit"], ZERO)
        self.assertGreaterEqual(amounts["proration_charge"], ZERO)
        self.assertLess(invoice.total, ZERO)

    def test_change_on_period_start_gives_full_period_lines(self):
        subscription = make_subscription(plan="starter", seats=3)
        invoice = proration_invoice(subscription, "team", DEFAULT_PERIOD_START)
        amounts = line_amounts(invoice)
        self.assertEqual(amounts["proration_credit"], Decimal("-24.00"))
        self.assertEqual(amounts["proration_charge"], Decimal("45.00"))


class RoundingTest(unittest.TestCase):
    def test_each_line_is_rounded_once_from_its_unrounded_amount(self):
        # Credit: 24.00 * 10 / 31 = 7.7419... -> 7.74.
        # Rounding the daily rate first would give 0.77 * 10 = 7.70.
        # Charge: 45.00 * 10 / 31 = 14.5161... -> 14.52.
        # Rounding the daily rate first would give 1.45 * 10 = 14.50.
        subscription = make_subscription(plan="starter", seats=3)
        invoice = proration_invoice(subscription, "team", CHANGE_DATE)
        amounts = line_amounts(invoice)
        self.assertEqual(amounts["proration_credit"], Decimal("-7.74"))
        self.assertEqual(amounts["proration_charge"], Decimal("14.52"))


class AddonPriceTest(unittest.TestCase):
    def test_credit_uses_old_plan_addon_price_and_charge_uses_new_plan_price(self):
        # starter: 3 * 8.00 + sso 40.00 = 64.00. Credit: 64.00 * 10 / 31 = 20.645... -> 20.65.
        # business includes sso: 3 * 27.00 = 81.00. Charge: 81.00 * 10 / 31 = 26.129... -> 26.13.
        # Pricing the credit's add-on on the new plan (0.00) gives 24.00 * 10 / 31 -> 7.74.
        subscription = make_subscription(plan="starter", seats=3, addons=("sso",))
        invoice = proration_invoice(subscription, "business", CHANGE_DATE)
        amounts = line_amounts(invoice)
        self.assertEqual(amounts["proration_credit"], Decimal("-20.65"))
        self.assertEqual(amounts["proration_charge"], Decimal("26.13"))

    def test_charge_includes_a_priced_addon_on_the_new_plan(self):
        # starter 3 * 8.00 + sso 40.00 = 64.00. team 3 * 15.00 + sso 40.00 = 85.00.
        # Charge: 85.00 * 3 / 31 = 8.2258... -> 8.23. Per-component rounding gives 8.22.
        subscription = make_subscription(plan="starter", seats=3, addons=("sso",))
        invoice = proration_invoice(subscription, "team", CHANGE_DATE_3_DAYS_LEFT)
        amounts = line_amounts(invoice)
        self.assertEqual(amounts["proration_credit"], Decimal("-6.19"))
        self.assertEqual(amounts["proration_charge"], Decimal("8.23"))

    def test_every_addon_is_summed_on_each_plan(self):
        # starter 24.00 + sso 40.00 + audit_log 25.00 = 89.00: 89.00 * 3 / 31 = 8.6129... -> 8.61.
        # team 45.00 + sso 40.00 + audit_log 25.00 = 110.00: 110.00 * 3 / 31 = 10.6451... -> 10.65.
        subscription = make_subscription(plan="starter", seats=3, addons=("sso", "audit_log"))
        invoice = proration_invoice(subscription, "team", CHANGE_DATE_3_DAYS_LEFT)
        amounts = line_amounts(invoice)
        self.assertEqual(amounts["proration_credit"], Decimal("-8.61"))
        self.assertEqual(amounts["proration_charge"], Decimal("10.65"))


class SeatCountTest(unittest.TestCase):
    def test_both_lines_are_priced_on_the_unchanged_seat_count(self):
        # team 5 * 15.00 = 75.00: 75.00 * 10 / 31 = 24.19. business 5 * 27.00 = 135.00: 43.55.
        subscription = make_subscription(plan="team", seats=5)
        invoice = proration_invoice(subscription, "business", CHANGE_DATE)
        amounts = line_amounts(invoice)
        self.assertEqual(amounts["proration_credit"], Decimal("-24.19"))
        self.assertEqual(amounts["proration_charge"], Decimal("43.55"))

    def test_builder_does_not_change_the_subscription(self):
        subscription = make_subscription(plan="team", seats=5)
        proration_invoice(subscription, "business", CHANGE_DATE)
        self.assertEqual(subscription.plan, "team")
        self.assertEqual(subscription.seats, 5)
        self.assertIsNone(subscription.pending_change)


class MissingPriceTest(unittest.TestCase):
    def test_unlisted_new_plan_raises_naming_plan_and_currency(self):
        subscription = make_subscription(plan="team", currency="EUR")
        with self.assertRaises(ValueError) as context:
            proration_invoice(subscription, "business", CHANGE_DATE)
        self.assertIn("business", str(context.exception))
        self.assertIn("EUR", str(context.exception))

    def test_unlisted_old_plan_raises_naming_plan_and_currency(self):
        subscription = make_subscription(plan="business", currency="EUR")
        with self.assertRaises(ValueError) as context:
            proration_invoice(subscription, "team", CHANGE_DATE)
        self.assertIn("business", str(context.exception))
        self.assertIn("EUR", str(context.exception))

    def test_listed_seat_rate_raises_for_a_missing_row(self):
        with self.assertRaises(ValueError):
            listed_seat_rate("business", "EUR")

    def test_renewal_invoice_still_reads_a_missing_price_as_zero(self):
        invoice = renewal_invoice(make_subscription(plan="business", currency="EUR", seats=2))
        self.assertEqual(invoice.total, ZERO)

    def test_unknown_new_plan_is_rejected_with_the_name(self):
        with self.assertRaises(ValueError) as context:
            proration_invoice(make_subscription(), "platinum", CHANGE_DATE)
        self.assertIn("platinum", str(context.exception))


class DateRangeTest(unittest.TestCase):
    def test_change_on_period_end_is_rejected(self):
        with self.assertRaises(ValueError) as context:
            proration_invoice(make_subscription(), "business", DEFAULT_PERIOD_END)
        self.assertIn(DEFAULT_PERIOD_END.isoformat(), str(context.exception))

    def test_change_before_period_start_is_rejected(self):
        with self.assertRaises(ValueError) as context:
            proration_invoice(make_subscription(), "business", DAY_BEFORE_PERIOD_START)
        self.assertIn(DAY_BEFORE_PERIOD_START.isoformat(), str(context.exception))


if __name__ == "__main__":
    unittest.main()
