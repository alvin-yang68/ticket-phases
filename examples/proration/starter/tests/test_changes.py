import unittest
from datetime import date

from billing.changes import (
    apply_scheduled_changes,
    change_subscription_plan,
    schedule_plan_change,
)
from tests.helpers import make_subscription, utc


class ChangeSubscriptionPlanTest(unittest.TestCase):
    def test_change_waits_for_the_next_renewal(self):
        subscription = make_subscription(plan="starter")
        change_subscription_plan(subscription, "team", utc(2027, 3, 10))
        self.assertEqual(subscription.plan, "starter")
        self.assertEqual(subscription.pending_change.effective_on, date(2027, 4, 1))

    def test_unknown_plan_is_rejected(self):
        with self.assertRaises(ValueError):
            change_subscription_plan(make_subscription(), "platinum", utc(2027, 3, 10))

    def test_same_plan_is_rejected(self):
        with self.assertRaises(ValueError):
            change_subscription_plan(make_subscription(plan="team"), "team", utc(2027, 3, 10))


class ScheduledChangesTest(unittest.TestCase):
    def test_support_can_schedule_a_change_inside_the_period(self):
        subscription = make_subscription(plan="team")
        schedule_plan_change(subscription, "business", date(2027, 3, 16))
        self.assertEqual(subscription.pending_change.new_plan, "business")

    def test_day_outside_the_period_is_rejected(self):
        with self.assertRaises(ValueError):
            schedule_plan_change(make_subscription(), "business", date(2027, 5, 2))

    def test_job_applies_a_change_whose_day_has_come(self):
        subscription = make_subscription(plan="team")
        schedule_plan_change(subscription, "business", date(2027, 3, 16))
        changed = apply_scheduled_changes([subscription], utc(2027, 3, 16, hour=0, minute=5))
        self.assertEqual(changed, [subscription])
        self.assertEqual(subscription.plan, "business")
        self.assertIsNone(subscription.pending_change)

    def test_job_leaves_a_change_whose_day_has_not_come(self):
        subscription = make_subscription(plan="team")
        schedule_plan_change(subscription, "business", date(2027, 3, 16))
        changed = apply_scheduled_changes([subscription], utc(2027, 3, 15, hour=0, minute=5))
        self.assertEqual(changed, [])
        self.assertEqual(subscription.plan, "team")


if __name__ == "__main__":
    unittest.main()
