"""Plan changes. Today every change waits for a date and is applied by the nightly job."""

from billing.models import PendingChange
from billing.plans import check_plan


def change_subscription_plan(subscription, new_plan, at):
    """A customer asks to move to `new_plan`. The change waits for the next renewal.

    `at` is the instant of the request. It is not used yet.
    """
    check_plan(new_plan)
    if new_plan == subscription.plan:
        raise ValueError(f"subscription is already on plan {new_plan!r}")
    subscription.pending_change = PendingChange(new_plan, subscription.period_end)
    return subscription.pending_change


def schedule_plan_change(subscription, new_plan, effective_on):
    """Support tool: move a customer on an agreed day, such as the day a contract starts."""
    check_plan(new_plan)
    if not subscription.period_start <= effective_on <= subscription.period_end:
        raise ValueError(
            f"effective_on {effective_on} is outside the current period "
            f"{subscription.period_start} to {subscription.period_end}"
        )
    subscription.pending_change = PendingChange(new_plan, effective_on)
    return subscription.pending_change


def apply_scheduled_changes(subscriptions, now):
    """Nightly job, started at 00:05 UTC. Applies each pending change whose day has come.

    Returns the subscriptions it changed.
    """
    today = now.date()
    changed = []
    for subscription in subscriptions:
        change = subscription.pending_change
        if change is not None and change.effective_on <= today:
            subscription.plan = change.new_plan
            subscription.pending_change = None
            changed.append(subscription)
    return changed
