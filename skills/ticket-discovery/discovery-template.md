# <TICKET-ID>: <ticket title>

Written <YYYY-MM-DD HH:mm UTC> by the discovery session.

## Ticket

<The ticket text, copied in full. If it is long, give a faithful summary and say where the original is.>

## Acceptance criteria

<A numbered list. Each item is something a test or a person can check.>

## Scope

**In:** <what this ticket changes>

**Out:** <what it does not change>

## Current behaviour

<Focus on existing behaviour relevant to the ticket's scope, decisions and risks. Give a file:line for every claim. List every entry point that reaches the behaviour being changed. Do not restate code that reads plainly.>

## Load-bearing decisions

| # | Decision | Alternative rejected | Reason | Who decided |
|---|---|---|---|---|
| D1 | | | | |

## Risks

| # | Risk | Rating | Why this rating | How to verify |
|---|---|---|---|---|
| R1 | | | | |

<For a HIGH risk that no test can prove, write the manual check in the last column and who approved it.>

## Deferred

<What is left out of this ticket, and why.>

<For each question that still waits for an answer: who was asked, the default that was proposed, and whether the human said work may start before the answer arrives.>

## Implementation plan

<One "### PR" section for each pull request, numbered from 1. Delete the sections you do not need, or add more.>

### PR 1: <one purpose>

- Covers acceptance criteria: <numbers>
- Covers risks: <risk ids>
- Depends on: <earlier pull requests, or "nothing">
- Files and signatures: <each file, the functions added or changed with their signatures, and one line on what each does. No code.>
- Safe to release without the later pull requests because: <one sentence>

### PR 2: <one purpose>

- Covers acceptance criteria: <numbers>
- Covers risks: <risk ids>
- Depends on: <earlier pull requests, or "nothing">
- Files and signatures: <each file, the functions added or changed with their signatures, and one line on what each does. No code.>
- Safe to release without the later pull requests because: <one sentence>

## Plan review

<Filled in at step 5. One line for each finding of the single plan review: its rating, then Fix, Contest or Escalate, then what changed or the evidence. Write "None" if there were no findings. Then anything the reviewer could not check.>

## Corrections

<Empty at first. A later session that finds a mistake fixes the section above in place and adds a timestamped line here: what changed and why. A change to a decision, an acceptance criterion or planned behaviour also records who approved it.>
