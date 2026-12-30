import unittest
from decimal import Decimal

from billing.invoicing import renewal_invoice, renewal_is_due
from billing.money import ZERO, round_money
from tests.helpers import lines_of_kind, make_subscription, utc


class RenewalInvoiceTest(unittest.TestCase):
    def test_seats_line_is_rate_times_seats(self):
        invoice = renewal_invoice(make_subscription(plan="team", seats=5))
        self.assertEqual(invoice.total, Decimal("75.00"))

    def test_eur_customer_uses_eur_rates(self):
        invoice = renewal_invoice(make_subscription(plan="starter", seats=4, currency="EUR"))
        self.assertEqual(invoice.currency, "EUR")
        self.assertEqual(invoice.total, Decimal("30.00"))

    def test_addons_are_charged_on_plans_that_do_not_include_them(self):
        invoice = renewal_invoice(make_subscription(plan="team", addons=("sso", "audit_log")))
        for line in lines_of_kind(invoice, "addon"):
            self.assertGreater(line.amount, ZERO)
        self.assertEqual(invoice.total, Decimal("140.00"))

    def test_addons_included_in_business_cost_nothing(self):
        invoice = renewal_invoice(make_subscription(plan="business", addons=("sso",)))
        for line in lines_of_kind(invoice, "addon"):
            self.assertEqual(line.amount, ZERO)

    def test_free_plan_invoice_is_zero(self):
        invoice = renewal_invoice(make_subscription(plan="free", seats=3))
        self.assertEqual(invoice.total, ZERO)


class RenewalDueTest(unittest.TestCase):
    def test_not_due_inside_the_period(self):
        self.assertFalse(renewal_is_due(make_subscription(), utc(2027, 3, 20)))

    def test_due_on_the_first_day_after_the_period(self):
        self.assertTrue(renewal_is_due(make_subscription(), utc(2027, 4, 1)))

    def test_due_follows_the_customer_time_zone(self):
        behind_utc = make_subscription(utc_offset_minutes=-300)
        self.assertFalse(renewal_is_due(behind_utc, utc(2027, 4, 1, hour=2)))
        self.assertTrue(renewal_is_due(behind_utc, utc(2027, 4, 1, hour=5)))


class RoundMoneyTest(unittest.TestCase):
    def test_half_cent_rounds_up(self):
        self.assertEqual(round_money(Decimal("0.125")), Decimal("0.13"))


if __name__ == "__main__":
    unittest.main()
