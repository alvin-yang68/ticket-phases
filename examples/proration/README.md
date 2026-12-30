# Example walkthrough: mid-cycle plan changes (`BILL-142`)

**The plan covers three PRs. This example follows PR 1 through implementation and human review.** I used an earlier version of `ticket-phases` on [BILL-142](tickets/BILL-142.md), a fictional ticket about changing a subscription plan partway through a billing period.

I played the developer and wrote the simulated replies from the PM and tech lead. The [ticket files](ticket-files/) are the original agent outputs.

## Folder contents

- [starter/](starter/) contains the original billing module and 16 tests.
- `billing/`, `tests/` and `tickets/` show the result after PR 1 and one human review round. Run `python3 -m unittest` from this directory to run all 34 tests.
- `ticket-files/` contains the files you’d normally find under `.ticket-phases/`.
- [PROMPTS_USED.md](PROMPTS_USED.md) contains the exact prompts I sent at each turn.

## Suggested reading order

1. **Start with the [ticket](tickets/BILL-142.md).** A customer switching plans mid-cycle should get credit for the unused days and pay for the new plan over those same days.
2. **See what changed during [discovery](ticket-files/BILL-142/discovery.md).** The PM brought support-scheduled changes into scope (D7). I declined the proposed `expected_total` check (D13). The plan review led to six fixes and two decisions that came back to me.
3. **All 32 tests passed. [The first review failed](ticket-files/BILL-142/implementation-pr-1.md#run-1-fail).** The only proration test with an add-on used one that cost `0.00` on the new plan. Omitting it from the charge would have produced the same total.
4. **[The second review passed](ticket-files/BILL-142/implementation-pr-1.md#run-2-pass).** Two [new tests](tests/test_proration.py) check charges for one paid add-on and for two.
5. **Follow the [human review](ticket-files/BILL-142/implementation-pr-1.md#review-round-1-2026-12-22).** Decision D5 explained why the code needed a second price lookup. The other comment led to named dates in the tests and a [reusable rule](ticket-files/references/review-feedback.md) for future PRs.

## Session details

- **Phase 1 (`ticket-discovery`):** Claude Opus 5.5 (`high`), 5 human turns, ~12 min agent runtime.
- **Phase 2 (`ticket-implement`, PR 1):** Claude Haiku 5.5 (`low`) coding + Claude Opus 5.5 (`high`) running `ticket-diff-review`, 1 human turn, ~6 min runtime.
- **Phase 3 (`ticket-human-review`, PR 1):** Claude Opus 5.5 (`high`), 1 human turn, ~1 min runtime.

## What the tests still miss

**One edge case is still open.** The first diff review flagged the missing test for a change on the last day of a billing period. It was a non-blocking finding, so the fix focused on add-on pricing. All 34 tests could still pass if the code rejected a change on that last valid day.
