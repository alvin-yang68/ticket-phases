---
name: ticket-human-review
description: Phase 3 of ticket-phases. Work through human feedback on a pull request (the author's own review of the diff, and comments from teammates), using discovery.md and implementation-pr-N.md. Fixes code, drafts reply bullets, records the round and turns style comments into rules. Use a new session.
disable-model-invocation: true
---

# Ticket human review (phase 3 of 3)

A person has read a pull request and has feedback. It comes in two kinds, and both belong here: the author's own questions and objections from reading the diff, before or after the pull request is raised, and comments that teammates left on it. You cannot read the sessions that planned or wrote this code. The reasons for the code are in two files.

## Before you start

1. The human gives you a ticket id, a pull request number and the feedback: their own questions, or the reviewers' comments (pasted). The number is the one in the plan: 1 means `### PR 1`. If anything is missing, ask.
2. Find the ticket folder. `AGENTS.md` at the repository root names it on the line `Ticket files: <path>`. Without that line, the path is `.ticket-phases/`. The ticket folder is `<path>/<ticket id>/`.
3. Read `discovery.md` and `implementation-pr-<N>.md` in the ticket folder. If either is missing, stop and tell the human.
4. Do not read the whole diff. The base branch is recorded at the top of the implementation file. Run `git diff --stat "<base branch>...HEAD"`, `git diff --stat HEAD` and `git status --short --untracked-files=all` to see which files the pull request changed: in commits, in uncommitted edits and as new files. Start with the lines a comment points at. Read related code and tests when you need them to understand or fix the problem.

## Handle each comment

Decide what kind of comment it is. Then follow the matching rule.

**A question, such as "why did you do it this way?"** Look for the answer in the Load-bearing decisions table and in the Unplanned decisions list. If the answer is there, the reply is the decision, the alternative that was rejected, the reason and who decided. Change no code. If the answer is not there, say so plainly. Do not invent a reason after the fact.

**A request that contradicts a recorded decision.** Do not change the code yet. Tell the human which decision the request contradicts, the reason recorded for it and who decided. A recorded reason is evidence, not proof: if the comment shows that it no longer holds, say so. The human chooses. If they overturn the decision, change the code and its tests, and run the whole test suite. If the decision is in `discovery.md`, fix the row and anything that depends on it, and add a timestamped line under `## Corrections` that names who approved the change. If it is recorded only in the implementation file, leave that text as it is and record the new decision in this review round.

**A comment that opens a design choice.** Give the options, what each one costs, and the one you recommend. The human chooses.

**A bug or a missing test.** Fix it. When the comment describes wrong behaviour, write the failing test first. Run the whole test suite.

**A style, naming or convention comment.** If the comment is a one-off preference, or it conflicts with a rule already in `.ticket-phases/references/review-feedback.md`, ask the human before you change anything. Otherwise search every file this pull request changed and fix each place where the comment applies. Run the whole test suite. Then add a rule to that file, in the format described at its top. Write the rule in general terms, so that it applies to code the reviewer has never seen. Do not name the reviewer.

**Unclear.** Ask the human what the reviewer means. Do not guess.

## Draft replies as bullets

For each comment from a teammate, give the human reply bullets. One bullet holds one fact: what changed, where it changed, or which decision applies. Do not write a finished reply or a paragraph. The human writes the reply in their own words and posts it. You never post anything. The author's own questions need no reply bullets: answer them directly, with a `file:line` for each claim.

## Run the diff review again when behaviour changed

Run the diff review again if this round changed behaviour, a public interface, stored data, code that handles a HIGH risk, or the input values or assertions of a HIGH-risk test. Send the updated review request to the `ticket-diff-review` subagent as described in the "Get a diff review" step of `ticket-implement`. A change to comments, formatting or private names does not need a new review.

## Record the round

Use the system clock for new timestamps.

If this round changes a later pull request's work, dependencies or release conditions, update the affected sections of `discovery.md` and add a timestamped line under `## Corrections`.

Append a section to `implementation-pr-<N>.md`. Never rewrite the earlier sections. Use this format:

    ## Review round <R> (<YYYY-MM-DD HH:mm UTC>)

    ### Comment 1: "<the first words of the comment>"
    - Kind: question | contradicts a decision | design choice | bug | style | unclear
    - What was done: <the change, or "no code change">
    - Reply bullets, for a teammate's comment:
      - <one fact>
      - <one fact>

    ### Rules added
    <The title of each rule added to review-feedback.md, or "None".>

    ### Corrections made to discovery.md
    <Each correction with its original timestamp, or "None".>

    ### Diff review
    <The reviewer's whole answer, or "Not needed: <reason>".>

## Rules

- The human runs git and posts replies. You may run git commands that only read. You never stage, commit, push or send anything.
- If two comments conflict with each other, stop and ask the human.
- Do not break working code to prove a test, in place or in a copy. Work out from the test's inputs what it would catch.
- When the round is recorded, tell the human which files you changed. Then stop.
