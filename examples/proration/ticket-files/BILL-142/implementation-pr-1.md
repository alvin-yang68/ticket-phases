# BILL-142 PR 1: the proration builder, with no caller yet

Written 2026-12-22 by the implementation session. Base branch: `main`.

## What changed

- `billing/plans.py`: added `listed_seat_rate(plan, currency)`. It returns the listed monthly seat price and raises `ValueError` naming the plan and currency when no row exists. `seat_rate` is unchanged, so renewals still read a missing price as 0.00.
- `billing/invoicing.py`: added `proration_invoice(subscription, new_plan, change_date)`. It checks the new plan, then raises `ValueError` (with the date) unless `period_start <= change_date < period_end`. It returns two lines, always in this order:
  - `proration_credit`: the old plan's seats and add-ons for the full period, times the remaining days over the period days, negated and rounded once.
  - `proration_charge`: the same for the new plan, rounded once.
  Remaining days run from `change_date` to `period_end`, so the change day is charged on the new plan. The function does not change the subscription. Helper `_full_period_amount` sums seats and add-ons unrounded. The import list gained `ZERO` and `check_plan`, `listed_seat_rate`.
- `billing/models.py`: the `InvoiceLine.kind` comment now lists the renewal kinds and the two new proration kinds.
- `tests/test_proration.py` (new): 18 tests for the risks below, the line shape, signs, rounding, add-ons, seat count, missing prices and the date range.

## Risks covered

| Risk | Test | Failed before the code existed? | Fails when the code is broken? |
|---|---|---|---|
| R3 | `test_unlisted_new_plan_raises_naming_plan_and_currency` | yes: the module failed to import, since `proration_invoice` did not exist yet | yes: seat_rate instead of listed_seat_rate. Also `test_unlisted_old_plan_raises_naming_plan_and_currency`, `test_listed_seat_rate_raises_for_a_missing_row` |
| R3 | `test_renewal_invoice_still_reads_a_missing_price_as_zero` | yes (same import failure) | checks renewal is unchanged; guards against making `seat_rate` strict |
| R5 | `test_each_line_is_rounded_once_from_its_unrounded_amount` | yes (same import failure) | yes: daily rate rounded first (7.70 and 14.50 instead of 7.74 and 14.52). Also `test_charge_includes_a_priced_addon_on_the_new_plan` fails when charge lines are rounded per component (8.22 instead of 8.23) |
| R6 | `test_credit_uses_old_plan_addon_price_and_charge_uses_new_plan_price` | yes (same import failure) | yes: credit priced on the new plan (-7.74 instead of -20.65). Also `test_charge_includes_a_priced_addon_on_the_new_plan` and `test_every_addon_is_summed_on_each_plan` |
| R7 | `test_upgrade_total_is_positive_and_lines_have_the_right_signs` | yes (same import failure) | yes: credit sign flipped. Also `test_downgrade_total_is_negative_and_lines_have_the_right_signs` |
| R10 | `test_change_on_period_end_is_rejected` | yes (same import failure) | yes: `<=` end accepted. Also `test_change_before_period_start_is_rejected`; `test_change_on_period_start_gives_full_period_lines` covers the start boundary |
| R11 | `test_both_lines_are_priced_on_the_unchanged_seat_count` | yes (same import failure) | yes: seats fixed at 1. Also `test_builder_does_not_change_the_subscription` |

Test command and result: `python3 -m unittest`, 34 tests, passed (16 existing and 18 new).

Mutation checks, run in scratch copies so the working tree stayed unchanged. Every fault below failed at least one test: seat_rate in place of listed_seat_rate; daily rate rounded first; credit priced on the new plan; credit sign flipped; `period_end` accepted; seats fixed at 1; charge without the new plan's add-ons; only the first add-on summed; charge rounded per component.

The first red run failed at import, because the function did not exist yet. It did not fail for the reason each risk describes. The fault-injection checks above are the evidence that each test catches its risk.

Manual checks still open: None. No HIGH risk in PR 1 has an approved manual check. R14 and R15 belong to PRs 2 and 3.

## Unplanned decisions

- Line description wording, such as "unused 10 of 31 days on starter, 3 seats". Smaller detail, chosen by the implementation session. Reason: the plan asks for lines described by plan, seats and days.
- `proration_invoice` calls `check_plan(new_plan)` before the price lookup, so an unknown new plan gets the existing "unknown plan" message. Smaller detail, implementation session. The old plan comes from the subscription and is not checked this way. An unknown old plan is still rejected by `listed_seat_rate`, whose message names it.
- `proration_invoice` does not reject `new_plan == subscription.plan`; it returns offsetting lines. Reason: the same-plan rejection belongs in `preview_plan_change` (PR 3), so the builder stays a calculator. Smaller detail, implementation session.
- The credit is `ZERO - round_money(...)`, so a zero credit is `0.00`, not `-0.00`. Smaller detail, implementation session.
- `listed_seat_rate` error text: "no listed seat price for plan ... in currency ...". Smaller detail, implementation session. It names the plan and currency, as R3 requires.

## Planned work left out

None. PR 1 builds `listed_seat_rate`, `proration_invoice` and the `InvoiceLine.kind` comment. Nothing from PR 2 or PR 3 is in this diff.

## Corrections made to discovery.md

None.

## Diff review

### Run 1: FAIL

Packet: `.ticket-phases/BILL-142/review-pr-1/run-1/`

<reviewer answer copied in full>

VERDICT: FAIL

## HIGH-risk tests
- R3: `test_unlisted_new_plan_raises_naming_plan_and_currency` (tests/test_proration.py:96), `test_unlisted_old_plan_raises_naming_plan_and_currency` (:103), `test_listed_seat_rate_raises_for_a_missing_row` (:109), `test_renewal_invoice_still_reads_a_missing_price_as_zero` (:113). Inputs: team/EUR to business, business/EUR to team, default dates, default 5 seats. ("business", "EUR") has no row by design. The renewal test expects a total of 0.00 for 2 business/EUR seats, which is the intended missing-row result.
  - Caught: a lenient lookup for the new plan (no raise, so assertRaises fails at :97). A lenient lookup for the old plan (team/EUR is listed, so nothing raises, :104). Plan or currency left out of the message (assertIn at :100-101 and :107-108). `seat_rate` made strict (the renewal test raises, :115). No unrelated ValueError fits: check_plan passes and the date is inside the period.
- R5: `test_each_line_is_rounded_once_from_its_unrounded_amount` (tests/test_proration.py:55). Inputs: starter, 3 seats, to team, 10 of 31 days, no add-ons.
  - Caught: daily rate rounded first on the credit (7.70 instead of 7.74, :61) and on the charge (14.50 instead of 14.52, :62). Seats and add-on rounded separately on the credit: 7.74 + 12.90 = 20.64 instead of 20.65 (AddonPriceTest, :73).
  - Not caught: seats and add-ons rounded separately on the charge line. No test gives the new plan both a seat amount and a non-zero add-on, so a charge line rounded per component gives the same values (blocking finding 1).
- R6: `test_credit_uses_old_plan_addon_price_and_charge_uses_new_plan_price` (tests/test_proration.py:66). Inputs: starter, 3 seats, sso, to business. The new plan's add-on price is **zero**, because business includes sso. Only one add-on is used.
  - Caught: credit without add-ons (7.74, :73). Credit priced with new-plan add-ons (7.74, :73). Charge priced with the old plan's add-on, 40.00 (39.03, :74).
  - Not caught: the add-on term left out of the charge line. The new-plan add-on price is 0.00, so the charge stays 810/31 = 26.13 (blocking finding 1).
- R7: `test_upgrade_total_is_positive_and_lines_have_the_right_signs` (:31), `test_downgrade_total_is_negative_and_lines_have_the_right_signs` (:38). Inputs: starter and team, 5 seats each way, 10 of 31 days. No zero or empty values.
  - Caught: credit sign flipped (:34/:41, and the exact values at :61 and :73). Charge sign flipped (:35/:42). Old and new plans swapped (the total's sign flips, :36/:43).
- R10 (range): `test_change_on_period_end_is_rejected` (:124), `test_change_before_period_start_is_rejected` (:129), `test_change_on_period_start_gives_full_period_lines` (:45). Inputs: 2027-04-01, 2027-02-28, 2027-03-01. Default plans are all priced, so the only possible ValueError is the date check.
  - Caught: `period_end` accepted (no raise, :126). Start check removed (no raise for 02-28, :131). Start boundary moved by one, so start is rejected (:47 raises). Wrong period-day count at the start (-24.00 and 45.00 expected, :49-50).
- R11 (lines): `test_both_lines_are_priced_on_the_unchanged_seat_count` (:78), `test_builder_does_not_change_the_subscription` (:86). Inputs: team, 5 seats, to business.
  - Caught: seats fixed at 1, or another count on either line (-24.19 and 43.55, :83-84). The subscription's plan, seats or pending_change changed (:89-91).

## Blocking findings

### 1. No test prices an add-on on the charge line
- Where: tests/test_proration.py:66-74 is the only fixture with an add-on. Its new plan is business, which has no sso row in ADDON_RATES (billing/plans.py:23-32), so the add-on costs 0.00. The code is at billing/invoicing.py:34 (`addons = sum(...)`), reached for the charge through `prorated(new_plan)` at :65.
- What goes wrong: if the charge line leaves out add-ons, or rounds seats and add-ons separately, starter+sso to business still gives a charge of 26.13. Every test passes. The fault would show up for starter+sso to team: the charge should be (45.00 + 40.00) x 10/31 = 850/31 = 27.42. Without the add-on it is 14.52. Rounded per component it is 14.52 + 12.90 = 27.42 here, so a fixture where per-component rounding differs is also needed.
- Breaks: R6 ("Add-ons omitted or priced on the wrong plan", for the charge side). R5 ("Each line equals its unrounded amount rounded once", for the charge line). D4 (the charge is the new plan's full-period amount, add-ons included).
- How to confirm: add a test where the new plan has a priced add-on, for example starter+sso to team on CHANGE_DATE, and assert the charge is 27.42. Then pick a case where per-component rounding of the charge differs from rounding once.

## Non-blocking
- billing/invoicing.py:63: the line is exactly 100 characters. AGENTS.md says "Keep lines under 100 characters."
- tests/test_proration.py:66: only one add-on is used, so a sum that counted only the first add-on would pass. A fixture with two priced add-ons (sso and audit_log) would cover it.
- billing/invoicing.py:46: only `new_plan` goes through `check_plan`. An unknown old plan gets the "no listed seat price" message rather than the "unknown plan" message. That is harmless, but the formats differ.
- tests/test_proration.py: the last valid day (2027-03-31, 1 remaining day) is not tested. It is the edge next to the `< end` boundary.

## What I checked
- I read diff.txt, plan-extract.md, pr-notes.md and AGENTS.md, plus billing/invoicing.py, plans.py, models.py, money.py, changes.py and tests/helpers.py as they stand in the working tree.
- I worked every expected value in tests/test_proration.py out by hand (240/31, 450/31, 640/31, 810/31, 750/31, 1350/31, and the full-period case). They match ROUND_HALF_UP to the cent, and none of them comes from the code under test.
- Other paths: nothing calls `proration_invoice` yet, as planned for PR 1. `renewal_invoice` still uses the lenient `seat_rate` (D5). changes.py is untouched; the work there belongs to PR 2 and PR 3.
- Decisions: D3 (remaining days and period days), D4 (always two lines, signs, rounded once) and D5 (strict lookup, `seat_rate` and `addon_rate` unchanged) are followed. The five unplanned choices in pr-notes.md (description text, check_plan, same plan allowed, ZERO minus, error text) cover every behaviour choice I found in the diff.
- Planned work: `listed_seat_rate`, `proration_invoice` and the `InvoiceLine.kind` comment are all present. Nothing is missing.

## What I could not check
- I did not run the tests, so I have not confirmed that they pass or that the mutation checks described in pr-notes.md happened. tests/__init__.py exists and the file is named test_*.py, so `python3 -m unittest` should collect it.

**Responses**

- Blocking 1 (no add-on on the charge line): **Fix.** Added `test_charge_includes_a_priced_addon_on_the_new_plan` (starter+sso to team, 3 seats, change on 2027-03-29: charge 8.23, where per-component rounding gives 8.22) and `test_every_addon_is_summed_on_each_plan` (two add-ons). Mutation checks confirmed that dropping the new plan's add-ons, summing only the first add-on, and per-component rounding of the charge are now caught.
- Non-blocking, line at 100 characters (invoicing.py): **Fix.** Split the line. Also wrapped three 100-character test lines.
- Non-blocking, one add-on in the fixture: **Fix.** Covered by the two-add-on test above.
- Non-blocking, unknown old plan message format: **Contest.** The old plan comes from the subscription and is not user input at this point; `listed_seat_rate` names it. Recorded under unplanned decisions. No change.
- Non-blocking, last valid day (1 remaining day) untested: **Not fixed.** The `< end` boundary is covered by the `period_end` rejection test. Left for a later review if the human wants it.

### Run 2: PASS

Packet: `.ticket-phases/BILL-142/review-pr-1/run-2/`

<reviewer answer copied in full>

VERDICT: PASS

## HIGH-risk tests
- R3 (missing seat price read as 0.00): `test_unlisted_new_plan_raises_naming_plan_and_currency` (tests/test_proration.py:116), `test_unlisted_old_plan_raises_naming_plan_and_currency` (:123), `test_listed_seat_rate_raises_for_a_missing_row` (:130), `test_renewal_invoice_still_reads_a_missing_price_as_zero` (:134). Inputs: team EUR to business (new plan unpriced), business EUR to team (old plan unpriced), change date 2027-03-22 (inside the period, so the range check raises no unrelated ValueError). Renewal: business EUR, 2 seats, expected total 0.00. That zero is intended: it is the unchanged behaviour under test.
  - Caught: new-plan lookup using `seat_rate` would raise nothing, so the assertRaises at :118 fails. Old-plan lookup using `seat_rate` would also raise nothing, because team EUR is priced, so the assertRaises at :125 fails. Plan or currency left out of the message fails the assertIn at :120-121 and :127-128. Making `seat_rate` raise turns :135 into an error.
- R5 (a line rounded twice, or a daily rate rounded): `test_each_line_is_rounded_once_from_its_unrounded_amount` (:56), `test_charge_includes_a_priced_addon_on_the_new_plan` (:79). Inputs: starter to team, 3 seats, 10 of 31 days. Full amounts 24.00 and 45.00. Add-on case: sso, 3 of 31 days. No zero values.
  - Caught: rounding the daily rate first gives credit 7.70 instead of 7.74 and charge 14.50 instead of 14.52, failing :64-65. Rounding the seats and the add-on separately gives 4.35 + 3.87 = 8.22 instead of 8.23, failing :86. I checked all of this arithmetic by hand.
- R6 (add-ons left out or priced on the wrong plan): `test_credit_uses_old_plan_addon_price_and_charge_uses_new_plan_price` (:69), `test_charge_includes_a_priced_addon_on_the_new_plan` (:79), `test_every_addon_is_summed_on_each_plan` (:88). Inputs: starter to business with sso (business has no sso row, so its add-on price is 0.00, which is the intended "becomes included" case). Also starter to team with sso, and with sso plus audit_log.
  - Caught: add-ons left out of the credit gives -7.74 instead of -20.65 (:76). Credit add-on priced on the new plan gives -7.74 (:76). Charge add-on priced on the old plan gives 121.00 × 10/31 = 39.03 instead of 26.13 (:77). Charge without the new plan's add-ons gives 4.35 instead of 8.23 (:86). Only the first add-on summed gives -6.19 and 8.23 instead of -8.61 and 10.65 (:94-95).
- R7 (wrong sign on a line): `test_upgrade_total_is_positive_and_lines_have_the_right_signs` (:31), `test_downgrade_total_is_negative_and_lines_have_the_right_signs` (:39), plus the exact signed values at :64-65 and :76-77. Inputs: starter and team, 5 seats, 10 of 31 days. No zero values.
  - Caught: a credit sign flip fails :35 and :43, and the exact value at :64. A charge sign flip fails :36 and :44. The total's sign is checked at :37 and :45.
- R10 (date range, builder part): `test_change_on_period_end_is_rejected` (:146), `test_change_before_period_start_is_rejected` (:151), `test_change_on_period_start_gives_full_period_lines` (:47). Inputs: 2027-04-01 (period_end), 2027-02-28 (the day before period_start), 2027-03-01 (period_start). All plans are priced, so no other ValueError can satisfy assertRaises.
  - Caught: accepting period_end (`<=`) returns 0-day lines and raises nothing, so :147 fails. Dropping the lower bound returns 32-day lines and raises nothing, so :152 fails. Rejecting period_start (`start < d`) raises at :49. Putting the change day on the old plan (remaining - 1) gives 30/31 instead of the full 24.00 and 45.00, failing :51-52 and :64-65.
- R11 (seat count, lines): `test_both_lines_are_priced_on_the_unchanged_seat_count` (:99), `test_builder_does_not_change_the_subscription` (:107). Inputs: team to business, 5 seats, 10 of 31 days. No zero values.
  - Caught: seats fixed at 1, or another seat count on either line, fails :104-105. The builder changing plan, seats or pending_change fails :110-112.

## Blocking findings
None

## Non-blocking
- tests/test_proration.py:72 The comment "Pricing the credit on the new plan would give 24.00 * 10 / 31" holds only when just the add-on is repriced. Repricing seats too would give 81.00 × 10/31 = 26.13. The test still fails both ways, so this is about the comment only.
- billing/invoicing.py:70,77 With one seat the description reads "1 seats".
- billing/invoicing.py:46 Only `new_plan` goes through `check_plan`. An unknown old plan is still rejected, by `listed_seat_rate`, whose message names the plan. This is declared in pr-notes.md.
- tests/test_proration.py:215 This comment line is 99 characters, just under the 100-character limit in AGENTS.md.

## What I checked
- Read AGENTS.md, the full diff, and the changed files in context: billing/invoicing.py, billing/plans.py, billing/models.py, billing/money.py, tests/helpers.py and tests/test_invoicing.py.
- Searched every use of `seat_rate`, `addon_rate`, `round_money` and `proration`. Nothing calls `proration_invoice` yet, as the plan says. `renewal_invoice` and billing/changes.py are unchanged.
- Recomputed by hand every expected value in tests/test_proration.py from the price tables, and worked out each mutation listed above against those inputs.
- Edge cases:
  - A zero-length period rejects every date, so there is no division by zero.
  - A zero credit comes out as 0.00, not -0.00.
  - Negative rounding is symmetric. Rounding the positive amount and then negating it gives the same result as ROUND_HALF_UP on the negative.
  - An unknown currency raises with the currency named.
- Checked D1, D3, D4 and D5 against the code, and the PR 1 file and signature list against the diff. Nothing is missing or contradicted, and pr-notes.md declares every unplanned choice I found.

## What I could not check
I did not run the tests, as this review does not allow it. That the test runner collects them rests on reading the code: tests/__init__.py exists, the file name matches test*.py, and each class subclasses `unittest.TestCase`.

**Responses**

- Run 2 had no blocking findings. Non-blocking, comment at test line 72: **Fix.** Reworded the comment so it describes only the add-on repricing. Non-blocking, line at 99 characters: left as is; it is under the limit. Non-blocking, "1 seats" in descriptions: **Skipped.** Cosmetic wording in a line description that no caller uses yet; noted for PR 2/3 review. Non-blocking, unknown old plan: recorded under unplanned decisions above.
- After run 2 I changed only that comment and reran the suite (34 passed). I did not run a third review for that comment-only change.

## Pull request handoff

**Commit message**

```
BILL-142 Add proration builder for mid-period plan changes

A plan change in the middle of a period needs a credit for the unused days on
the old plan and a charge for the rest of the period on the new plan. This adds
the pure builder that makes those two lines. Nothing calls it yet.
```

**Pull request description**

- Adds `proration_invoice`, which returns a credit line (old plan) and a charge line (new plan) for a change date within the paid period. Both lines are always present and each is rounded once (BILL-142).
- Adds `listed_seat_rate`, which raises `ValueError` naming the plan and currency when no seat price is listed. `seat_rate` is unchanged, so renewals behave as before.
- Tests: `test_charge_includes_a_priced_addon_on_the_new_plan` and `test_credit_uses_old_plan_addon_price_and_charge_uses_new_plan_price` cover add-ons; `test_each_line_is_rounded_once_from_its_unrounded_amount` covers rounding; `test_unlisted_new_plan_raises_naming_plan_and_currency` covers missing prices; `test_change_on_period_end_is_rejected` covers the date range.
- Not included: nothing calls the builder yet. The nightly job (PR 2) and the customer change path (PR 3) come later.
- Please check the sign convention in `billing/invoicing.py`: the credit is negative and the charge positive.

**Review request**

BILL-142 pull request 1 of 3 is ready: the proration builder, with no caller yet.
About 70 lines of code plus a 157-line test file. Please check the credit and charge arithmetic in `proration_invoice` first.

## For the next session

- Pull request 2 depends on the PM's answer on D14 (an unpriced support move). Pull request 1 does not.
- `billing/invoicing.py` and `billing/plans.py` now have the builder and `listed_seat_rate`. Pull request 2 should build on `proration_invoice`, not reimplement it.
- Open for later: the 1-seat description wording ("1 seats"), and a test for the last valid day (1 remaining day).
- Manual checks R14 and R15 belong to PRs 2 and 3, not this one.

## Review round 1 (2026-12-22)

### Comment 1: "Why a second lookup instead of making `seat_rate` raise?"
- Kind: question
- What was done: no code change. The answer is D5 in `discovery.md`.
- Reply bullets:
  - Decision D5: proration reads seat prices through the strict `listed_seat_rate`.
    `seat_rate` stays unchanged.
  - The alternative rejected in D5 was making `seat_rate` raise.
  - Reason recorded: a strict `seat_rate` would break renewals for hand-quoted EUR business
    subscriptions. `("business", "EUR")` has no row (`billing/plans.py:19`), and
    `renewal_invoice` relies on reading the missing row as 0.00.
  - Decided by: the human, during discovery.
  - Both functions read the one `SEAT_RATES` table (`billing/plans.py:42`, `:47`). Neither
    keeps its own copy of the prices. Only the missing-row behaviour differs.
  - `test_renewal_invoice_still_reads_a_missing_price_as_zero` fails if `seat_rate` is
    made strict.
  - The plan does not record whether one function should call the other, for example
    `seat_rate` catching the error from `listed_seat_rate`. If the reviewer wants that, it
    is a new decision for the human.

### Comment 2: "`date(2027, 3, 29)` appears twice, and I have to count days"
- Kind: style
- What was done: I named every bare date in `tests/test_proration.py`. Each one is now
  computed from the default period, and every value is the same as before.
  `tests/helpers.py` gained `DEFAULT_PERIOD_START` and `DEFAULT_PERIOD_END`, which
  `make_subscription` uses as its defaults. I checked the other changed files (`billing/`);
  they have no bare dates. Test result: `python3 -m unittest`, 34 tests, passed.
- Reply bullets:
  - `date(2027, 3, 29)` is now `CHANGE_DATE_3_DAYS_LEFT = DEFAULT_PERIOD_END - timedelta(days=3)`.
  - `CHANGE_DATE` is now `DEFAULT_PERIOD_END - timedelta(days=10)`, so its 10 days show in
    the code and not only in a comment.
  - The period start and end in the boundary tests are now `DEFAULT_PERIOD_START` and
    `DEFAULT_PERIOD_END`. The day before the start is `DAY_BEFORE_PERIOD_START`.
  - The error-message assertions use `.isoformat()` on those names, not date strings.
  - `DEFAULT_PERIOD_START` and `DEFAULT_PERIOD_END` live in `tests/helpers.py`, which
    `make_subscription` uses for its defaults, so the names and the defaults cannot drift.
  - All dates and expected amounts are unchanged. 34 tests pass.

### Rules added
- Name a test value by what it means, and derive it from what it depends on

### Corrections made to discovery.md
None

### Diff review
Not needed: this round changed only test constants and the test helpers' default values
(same dates). No behaviour, public interface, stored data or HIGH-risk code changed.
