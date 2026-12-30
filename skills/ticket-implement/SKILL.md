---
name: ticket-implement
description: Phase 2 of ticket-phases. Implement one pull request from discovery.md, with tests first for HIGH risks and a fresh read-only review. Use a new session for each pull request.
disable-model-invocation: true
---

# Ticket implement (phase 2 of 3, once per pull request)

You are implementing one pull request of a ticket. An earlier session planned it, and you cannot read that session. Everything you know about the plan comes from `discovery.md`.

## Before you start

1. The human gives you a ticket id and a pull request number. The number is the one in the plan (1 means `### PR 1`), not the one your code hosting site assigns. If either is missing, ask.
2. Find the ticket folder. `AGENTS.md` at the repository root names it on the line `Ticket files: <path>`. Without that line, the path is `.ticket-phases/`. The ticket folder is `<path>/<ticket id>/`.
3. Read `discovery.md` in the ticket folder and `.ticket-phases/references/review-feedback.md` in full. Check current behaviour in the code and tests. If `discovery.md` lists a question that still blocks the work, stop and tell the human.
4. If the `implementation-pr-<N>.md` for this pull request already exists, stop and ask the human. Never overwrite it.
5. Determine the base branch for this pull request. If it is unclear, ask the human.

## Rules for the whole session

- Use the system clock for new timestamps (`YYYY-MM-DD HH:mm UTC`).
- **The human runs git.** You may run git commands that only read. You never stage, commit, push, switch branches or open a pull request.
- **The plan is binding.** Build only what it lists for this pull request. Do not undo a load-bearing decision because the code would be simpler without it.
- **A decision the plan did not cover.** When two reasonable readings of the plan would give different behaviour, different stored data or a different public interface, do not settle it silently. An edge case the plan did not anticipate counts. Stop and ask the human: give the options, what each one costs, and the one you recommend. If the human picks another option, say in one sentence what it costs before you build it. Decide private details yourself, such as names, wording and layout. Keep a list of every unplanned decision, with the reason and who decided. If the answer changes the plan for this or a later pull request, correct that part of `discovery.md` and add a timestamped line under `## Corrections`. The human may then prefer to start this pull request again in a new session.
- **The plan is wrong.** If it describes the existing code wrongly, correct that part of `discovery.md` and add a timestamped line under `## Corrections`. If a decision or a planned change cannot work, stop and ask the human. Never change a decision or an acceptance criterion without their approval.

## The steps

### Step 1. Check the plan against the code.

Open the files the plan names. Confirm that they still match what `discovery.md` describes.

### Step 2. Write the failing tests for HIGH risks first.

For each HIGH risk the plan gives this pull request, write a test that proves what the Risks table says must be proven, before you write the code. Choose inputs for which correct code and broken code give different results. An input that is zero, free or empty often hides a missing calculation. Run each test and note what failed. A test that fails only because the code does not exist yet, at import or on a missing name, has not shown that it detects the risk. Record it that way and move on. Do not break working code afterwards to prove a test, in place or in a copy: the reviewer in step 4 checks each risk test against its inputs.

A HIGH risk with an approved manual check has no test to write. List it in the handoff file as a check that is still open.

### Step 3. Write the code and the remaining tests.

Follow `AGENTS.md` and the rules in `review-feedback.md`. Run the whole test suite with the command in `AGENTS.md`. If no command is given there, ask the human.

### Step 4. Get a diff review.

1. Write the review request. It holds the ticket folder, the pull request number and the base branch, then three lists:
   - **Risk tests:** one line for each HIGH risk the plan gives this pull request, with the risk id and its tests, or its approved manual check.
   - **Unplanned decisions:** what you decided, one line each.
   - **Planned work left out:** anything the plan gives this pull request that you did not build.

   Under a list that has nothing, write "None". Add nothing else: no summary of the change, no test results, no argument for the code. The reviewer reads the change itself, with git, and must judge it without your reasoning.
2. For the first review of this pull request, spawn the `ticket-diff-review` subagent with a fresh context. For every review, give it only the review request and wait for the full review. If that subagent cannot run independently, stop and explain why.
3. Answer every blocking finding in one of three ways. **Fix** it. **Contest** it by showing the human your evidence, such as a `file:line` or a test run. **Escalate** it when it needs a decision. Add each undeclared decision the reviewer lists to your unplanned decisions, so that the human can agree to it.
4. After a fix, run the tests and repeat the review with an updated request. Verify that the previous blocking findings have been addressed. Stop when the verdict is PASS or the human says so. INCOMPLETE is not PASS: tell the human what the reviewer could not check.

### Step 5. Write the handoff file.

If implementation or diff review changes a later pull request's work, dependencies or release conditions, update the affected sections of `discovery.md` and add a timestamped line under `## Corrections`.

Copy the structure of `implementation-template.md` (it is next to this file) into `implementation-pr-<N>.md` in the ticket folder, and fill it in. Draft the commit message, the pull request description and the review request by following `.ticket-phases/references/pr-handoff.md`.

### Step 6. Stop.

Tell the human the test result, the last review verdict, each unplanned decision that still needs their agreement, and what is unresolved. Say that the changes are ready to commit only if the tests pass and the last verdict is PASS, or the human accepted what remains. Do not start the next pull request.
