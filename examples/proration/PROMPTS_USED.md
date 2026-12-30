# Prompts used in the `BILL-142` run

Every `text` block below is the exact prompt sent to the agent during the run, followed by a brief summary of what the session did. See `ticket-files/` for the full generated files.

I played the developer handling the ticket and wrote the simulated PM and tech-lead replies; none of the agent-generated artifacts in `ticket-files/` were hand-edited afterward. I used an earlier version of the skills for this run.

## Environment setup

```sh
cp -R ticket-phases/examples/proration/starter proration && cd proration
git init -b main && git add -A && git commit -m "Billing module before BILL-142"
sh ../ticket-phases/install.sh claude .
```

Sessions were executed via Claude Code `2.1.336` in non-interactive mode so every turn could be logged cleanly:

```sh
claude -p --model <model> --effort <low|high> --output-format stream-json --verbose \
  --disallowedTools AskUserQuestion --settings '{"autoMemoryEnabled": false}'
```

Follow-up turns within the same phase used `--resume <session id>`. `HOME` and `CLAUDE_CONFIG_DIR` pointed to empty temporary directories so no personal config, memory, or extra skills were loaded, and disabling `AskUserQuestion` kept all agent questions in plain text.

## Phase 1: `ticket-discovery`

One session, five human turns (Claude Opus 5.5, `high` effort).

**Turn 1**

```text
/ticket-discovery BILL-142 (the ticket text is in `tickets/BILL-142.md`)
```

The agent mapped existing behaviour with `file:line` references and found every entry point modifying a plan, including a nightly batch job that switched plans without generating an invoice and compared dates in UTC. It raised eight questions with recommended options (including an `expected_total` check), drafted proposed-default messages for the PM and tech lead, and paused at Checkpoint 1.

**Turn 2**

```text
Answers below. Please proceed to the risks after this.

Q1: Option (a), reject. A visible error is fine here, and support can cancel the pending change for the customer.
Q5: Agreed, a strict lookup for proration only. Both directions (old plan and new plan).
Q6: Skip `expected_total`. The confirm page calls the preview again right before the change, so it's extra API surface for a rare case. Put it under deferred.
Q7: Always emit both lines.

I sent both messages. Replies:
- PM: OK with 1 and 2. Disagrees with 3: "Support-scheduled changes are where most of the manual credits come from. They should be prorated the same way."
- Tech lead: "A negative total is stored as account credit, we never refund to the card. The web app is the only caller, so changing the return type in place is fine."

On the PM's point, I think we need it anyway. If support moves a customer up mid-period with no charge and they downgrade through the new path a week later, do we credit days they never paid for? If yes, the nightly job has to be in this ticket (including its UTC date).
```

The agent confirmed the over-credit bug on subsequent downgrades, pulled the nightly job into scope, produced 18 rated risks with required test proofs, requested sign-off on two manual release checks, drafted a quick follow-up for the tech lead, and paused at Checkpoint 2.

**Turn 3**

```text
Risk list approved, ratings included.

R14 manual check approved, I'll set it up with support. R15 approved too. It gates the release of the job PR, not the merge.

I sent the message. Tech lead replied: "Fine with both. The runner already passes an aware datetime. Storing the invoices needs a change on my side, so don't release the job PR until I confirm."

Please proceed to the decisions and the split.
```

The agent flagged one remaining PM question with a proposed default, laid out 13 load-bearing decisions, proposed a 3-PR split with function signatures, listed deferred items, and paused at Checkpoint 3.

**Turn 4**

```text
Decisions and the split are approved, including D1, D8, D9 and D12.

On the new question, I sent the message to the PM and there's no reply yet. Proceed with (b) as the default and record it as waiting. It only blocks PR 2, so PR 1 can start.

Please write it up and run the plan review (keep `discovery.md` under 2,000 words).
```

The agent wrote `discovery.md` and ran `ticket-plan-review` once (2 Major, 6 Minor). It fixed six items directly and escalated two that affected scope or risk ratings, one of which caught a false assumption from Turn 2 (assuming support already had a function to cancel a pending change when none existed in the codebase).

**Turn 5**

```text
#1: Go with (a), add `cancel_plan_change` to PR 3. I assumed support already had a way to cancel, and they don't.
#8: Add R19 as you recommend.

`wc -w` puts the file at about 2,250 words. Please trim it back under 2,000 without dropping a decision, a risk or a signature, then hand over.
```

The agent applied both decisions, trimmed `discovery.md` to 1,995 words (14 decisions, 19 risks, 3 PRs), and completed Phase 1 without re-running the plan reviewer.

## Phase 2: `ticket-implement` (PR 1)

One fresh session, one human turn (Claude Haiku 5.5, `low` effort for coding; `ticket-diff-review` pinned to Claude Opus 5.5, `high` effort):

```sh
git checkout -b bill-142-pr-1
# added two lines to .claude/agents/ticket-diff-review.md frontmatter:
#   model: opus
#   effort: high
```

```text
/ticket-implement BILL-142 PR 1 (the base branch is `main`)
```

The session wrote the tests and implementation and spawned `ticket-diff-review`:

- **Run 1 (`FAIL`):** Flagged that the only add-on test switched a customer to a plan where that add-on costs `0.00`, meaning omitting add-ons from the new-plan charge line would still pass all 32 tests.
- **Fix & Run 2 (`PASS`):** Added two tests with priced add-ons on the destination plan and passed review (34 tests passing).

Committed on the branch before Phase 3:

```sh
git add -A && git commit -m "BILL-142 Add proration builder for mid-period plan changes"
```

## Phase 3: `ticket-human-review` (PR 1)

One fresh session, one human turn (Claude Opus 5.5, `high` effort) with two tech-lead PR review comments:

```text
/ticket-human-review BILL-142 PR 1

The tech lead left two comments on the PR:

1. `billing/plans.py:45`: "Why a second lookup instead of making `seat_rate` raise? Two functions over one table will drift."
2. `tests/test_proration.py:83`: "`date(2027, 3, 29)` appears twice, and I have to count days to see it means 3 days left. Give it a name, like `CHANGE_DATE` has. Same for the bare period start and end dates in the other tests."
```

- **Comment 1:** Left code untouched and drafted reply bullets directly from decision `D5` (chosen option, rejected alternative, recorded rationale, who decided, and guarding test), while explicitly noting what `D5` had *not* decided rather than inventing a rationale.
- **Comment 2:** Replaced bare dates across the PR's tests with named relative constants, re-ran all 34 tests, appended a general before/after rule to `review-feedback.md`, and logged `Review round 1` at the bottom of `implementation-pr-1.md`.

```sh
git add -A && git commit -m "BILL-142 Name the fixture dates in the proration tests"
```