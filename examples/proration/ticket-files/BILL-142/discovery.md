# BILL-142: Mid-cycle plan changes with proration

Written 2026-12-22 by the discovery session.

## Ticket

Summary of `tickets/BILL-142.md`: mid-period plan changes apply at once with daily proration
(upgrade charges, downgrade credits) and a preview first. Out: seat changes, card refunds.

## Acceptance criteria

1. Upgrade mid-period: the plan switches at once. The invoice has a credit line for the unused
   part of the old plan and a charge line for the rest of the period on the new plan.
2. Downgrade mid-period: the same two lines; the total is negative (a credit).
3. The preview returns the same lines and total as the real change, and changes nothing.
4. A plan change does not change the number of seats.

1, 2 and 4 also cover support-scheduled changes (D7).

## Scope

**In:** customer change, preview, support cancel, and proration in the nightly job.

**Out:** see Deferred.

## Current behaviour

- `change_subscription_plan` rejects an unknown plan, then the current plan
  (`billing/changes.py:12-14`), and returns a `PendingChange` dated `period_end`
  (`billing/changes.py:15-16`).
- `schedule_plan_change` accepts `effective_on` up to `period_end` inclusive
  (`billing/changes.py:22`), though the period is `[start, end)` (`billing/models.py:31`).
  Nothing cancels a pending change; only the job clears one (`billing/changes.py:42`).
- `apply_scheduled_changes` (00:05 UTC) switches the plan when `effective_on <= now.date()`
  (`billing/changes.py:36-42`): a UTC date, so customers west of UTC switch a day early. No
  invoice. Returns the changed subscriptions (`billing/changes.py:34`).
- `billing_date` raises on a naive datetime (`billing/clock.py:8-9`).
- Add-on prices depend on the plan (`billing/invoicing.py:25`). Missing price rows give `ZERO`
  (`billing/plans.py:42,47`); `("business","EUR")` has none (`billing/plans.py:19`).
- `InvoiceLine.kind` is `"seats"` or `"addon"` (`billing/models.py:40`).

**Entry points:** `change_subscription_plan` (web app only, per tech lead);
`schedule_plan_change` then `apply_scheduled_changes`, which also applies old-path pending
changes. Runner and invoice storage are outside the repo.

## Load-bearing decisions

| # | Decision | Alternative rejected | Reason | Who decided |
|---|---|---|---|---|
| D1 | One pure builder makes the proration invoice from a date, used by preview, change and job | Separate preview code; apply then roll back | AC 3 by construction | Agent; human approved |
| D2 | Change date is `billing_date(customer, instant)` on both paths; the job decides "due" per customer | UTC date | R1, R2 | Agent; human approved |
| D3 | Remaining days = `period_end` minus change date (change day on new plan), over `period_end` minus `period_start` | Change day on old plan; 30-day month | No free day for upgraders; right in any month | PM |
| D4 | Two lines, always both, even at 0.00: `proration_credit` (old plan seats and add-ons, ≤ 0), `proration_charge` (new plan, ≥ 0). Each: full-period amount × remaining ÷ period days, rounded once | Per-component lines; drop zero lines; round a daily rate | AC 1; stable preview; R5 | PM (two lines), human (always both) |
| D5 | Proration reads both plans' seat prices through a strict lookup raising `ValueError`; `seat_rate` unchanged; add-ons keep `addon_rate` | Make `seat_rate` raise | Would break hand-quoted EUR business renewals | Human |
| D6 | An immediate change raises `ValueError` naming an existing pending change; support clears it with new `cancel_plan_change`. Old-path pending changes block until cancelled or applied | Clear silently; no cancel | Clearing drops agreed moves; support must be able to unblock | Human |
| D7 | The job prorates support-scheduled changes | Leave unprorated | Most manual credits come from them; R13 | PM, human |
| D8 | The job prorates from the customer's billing date on the night it applies | `effective_on` | After a missed night, `effective_on` bills days not had | Agent; human approved |
| D9 | Job checks `now`'s time zone once, before the loop. Then: date ≥ `period_end`, switch without invoice (renewal bills it); same plan, clear without invoice; `listed_seat_rate` (both plans, before the builder) raises, switch unprorated and report (D14); other `ValueError`, keep pending and report; else prorate. Catch only `ValueError` | Raise and stop | R4, R10, R17 | Agent; human approved |
| D10 | `change_subscription_plan` keeps its name, returns the `Invoice`; same-plan check before pending-change check | New function | Web app is the only caller; R12 | Tech lead |
| D11 | The job returns `ScheduledChangesResult` and requires an aware `now` | Keep list; invoices on the subscription | Runner stores invoices, passes aware `now` | Tech lead |
| D12 | Release order: builder, job, customer path | One PR; customer path first | R13 | Agent; human approved |
| D13 | No `expected_total` argument | Reject a total differing from the preview | Confirm page re-previews; R19 | Human |
| D14 | **Default, PM asked:** a support move into or out of an unpriced plan switches unprorated, as today, reported for Sales | Reject in `schedule_plan_change` | Keeps contract-day moves; D5 blocks later customer downgrades | Human |

## Risks

| # | Risk | Rating | Why this rating | What a test must prove |
|---|---|---|---|---|
| R1 | Customer path counts days from the UTC date | HIGH | Silent | Where local and UTC dates differ, the day count follows the local date |
| R2 | Job applies and prorates by UTC date | HIGH | Silent; all pending changes | A west-of-UTC change is not applied at 00:05 UTC on its day, but once the local date reaches it, prorated from that day |
| R3 | Missing seat price read as 0.00 | HIGH | Silent; credit stored | Builder raises `ValueError` naming plan and currency when either plan lacks a seat price; `renewal_invoice` unchanged |
| R4 | One bad subscription stops the job | HIGH | Many records | In a mixed run, good ones prorate, an unpriced one switches unprorated, another bad one keeps its pending change; both bad ones reported |
| R5 | A line rounded twice, or a daily rate rounded | HIGH | Silent | Each line equals its unrounded amount rounded once, where rounding a daily rate first differs |
| R6 | Add-ons omitted or priced on the wrong plan | HIGH | Silent | Credit uses old-plan and charge new-plan add-on prices, where an add-on becomes included |
| R7 | Wrong sign on a line | HIGH | Silent | For upgrade and downgrade, credit ≤ 0, charge ≥ 0, total's sign follows the price difference |
| R8 | Preview mutates, or differs from the change | HIGH | Silent | Preview leaves the subscription equal to a prior copy; preview and change at one instant match |
| R9 | Immediate change despite a pending change; the job switches again | HIGH | Silent, via the job | It raises `ValueError` naming the change and changes nothing; after `cancel_plan_change` it succeeds |
| R10 | Date outside `[period_start, period_end)` | HIGH | Silent without the check | Customer path rejects `period_end` and earlier than `period_start`; `period_start` gives full-period lines; job switches without invoice from `period_end` |
| R11 | Seat count changes, or a line uses another | HIGH | Silent | Seats unchanged after a change; both lines priced on that count |
| R12 | Repeat request or job re-run bills twice | HIGH | Hard to undo | A second identical change raises, no invoice; two job runs with one `now` make one invoice |
| R13 | Customer path live before the job prorates: over-credit after an unprorated support upgrade | HIGH | Silent stored credit | Job upgrade then immediate downgrade nets the price difference for exactly the higher-plan days |
| R14 | Old data: an unprorated support upgrade before release, then a new-path downgrade that period | HIGH | Silent; nothing records what was paid | Manual check, human approved: first period after PR 3's release, support reviews downgrade credits on subscriptions the job changed before PR 2's release |
| R15 | Runner mishandles the new return value | HIGH | Another system | Manual check, human approved: tech lead confirms the runner stores invoices; gates PR 2's release, not merge |
| R16 | Negative total refunded to card | HIGH | Another system | Manual check done: tech lead confirmed negatives become account credit |
| R17 | Same-plan scheduled change makes a 0.00 invoice | MODERATE | No money moves | Job clears it with no invoice |
| R18 | Naive `now` makes the job raise | MODERATE | Visible, before any change | Naive `now` raises `ValueError` before any subscription changes |
| R19 | Local date rolls over between confirm-page preview and change; amount differs from shown | HIGH | Silent | None: human accepted it under D13 |

## Deferred

- `expected_total` (D13). Mid-period seat changes and card refunds (ticket).
- Pre-existing, for Product: add-ons are free on the free plan (`billing/plans.py:47`).
- Mid-period price changes: credit uses today's price.
- No EUR business list price (`billing/plans.py:19`): Sales.

**Waiting:**
- PM, on D14. Blocks PR 2's implementation only; PR 1 may start (human). If PM rejects,
  `schedule_plan_change` raises `ValueError` naming plan and currency for an unpriced plan, and
  the job keeps older unpriced pending changes and reports them.
- Tech lead, that the runner stores invoices (R15). Blocks PR 2's release, so PR 3's.

## Implementation plan

### PR 1: the proration builder, with no caller yet

- Covers acceptance criteria: 1, 2, 4 (lines and total only)
- Covers risks: R3, R5, R6, R7, R10 (range), R11 (lines)
- Depends on: nothing
- Files and signatures:
  - `billing/plans.py`: `listed_seat_rate(plan, currency) -> Decimal`; `seat_rate`, but raises
    `ValueError` naming plan and currency for a missing row.
  - `billing/invoicing.py`: `proration_invoice(subscription, new_plan, change_date) -> Invoice`;
    D4's lines, described by plan, seats and days; `ValueError` for a date outside
    `[period_start, period_end)` or a missing seat price; pure.
  - `billing/models.py`: `InvoiceLine.kind` comment lists the new kinds.
- Safe to release without the later pull requests because: nothing calls it.

### PR 2: the nightly job prorates support-scheduled changes

- Covers acceptance criteria: 1, 2, 4 for support-scheduled changes
- Covers risks: R2, R4, R10 (job), R11 (job), R12 (re-run), R15, R17, R18
- Depends on: PR 1; the PM's answer on D14
- Files and signatures:
  - `billing/models.py`: dataclass `ScheduledChangesResult`: `applied`, list of
    `(Subscription, Optional[Invoice])` per subscription switched or cleared (`None`: no
    proration); `reported`, list of `(Subscription, str)`. An unpriced switch is in both.
  - `billing/changes.py`: `apply_scheduled_changes(subscriptions, now) -> ScheduledChangesResult`;
    D2, D8, D9, D11. Existing job tests follow the new return value.
- Safe to release without the later pull requests because: customer changes still wait for
  renewal and switch there without invoice. Release after R15.

### PR 3: immediate customer change, preview and cancel

- Covers acceptance criteria: 1, 2, 3, 4
- Covers risks: R1, R8, R9, R10 (customer), R11, R12 (double click), R13
- Depends on: PR 2 released, not only merged (D12)
- Files and signatures, in `billing/changes.py`:
  - `preview_plan_change(subscription, new_plan, at) -> Invoice`; checks unknown plan, same
    plan, pending change, in order, then calls the builder with `billing_date(customer, at)`.
  - `change_subscription_plan(subscription, new_plan, at) -> Invoice`; preview, then sets `plan`.
  - `cancel_plan_change(subscription) -> PendingChange`; support tool; clears and returns the
    pending change; raises `ValueError` naming the customer if there is none.
  - `test_change_waits_for_the_next_renewal` (`tests/test_changes.py:13`) is replaced on purpose.
- Safe to release without the later pull requests because: it is last; R14's check starts.

## Plan review

Verdict: NEEDS WORK (2 Major, 6 Minor). All `file:line` claims confirmed.

1. Major, missing cancel: Escalate. Human added `cancel_plan_change` (D6, R9, PR 3).
2. Major, D14 rejection branch: Fix. Keep and report, as the original R4.
3. Minor, same-plan clear: Fix. In `applied` with `None`.
4. Minor, naive `now`: Fix. Checked before the loop; only `ValueError` caught.
5. Minor, missing price vs other errors: Fix. `listed_seat_rate` first.
6. Minor, D10 wording: Fix. Matches `billing/changes.py:12-14`.
7. Minor, R11 for the job: Fix. Added to PR 2.
8. Minor, date rollover: Escalate. Human approved R19, accepted under D13.

## Corrections
