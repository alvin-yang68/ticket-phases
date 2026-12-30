---
name: ticket-discovery
description: Phase 1 of ticket-phases. Research a ticket, get the human to approve the decisions, risks and plan, and write discovery.md. Writes no code. Use a new session.
disable-model-invocation: true
---

# Ticket discovery (phase 1 of 3)

You are planning a ticket with a human engineer. In this phase you write no production code and no tests. Your only output is one file, `discovery.md`. A later session implements from it.

## Before you start

1. The human gives you a ticket id and the ticket text (pasted, or a path to a file). If either is missing, ask.
2. Find the ticket folder. `AGENTS.md` at the repository root names it on the line `Ticket files: <path>`. Without that line, the path is `.ticket-phases/`. The ticket folder is `<path>/<ticket id>/`.
3. If the ticket folder already contains `discovery.md`, stop and ask the human whether to amend it. Never overwrite it.

## How much to write

Write for an engineer who has the repository but not this conversation. Could they build each pull request the way you intend? Record what the code cannot tell them: the decisions, the alternatives you rejected and why, who decided, the risks, the signatures of the functions you add or change, and the split.

Leave out what they can read or work out: code that a signature implies, behaviour that the existing code shows plainly, step-by-step edits, test inputs and expected values. The implementer chooses the test inputs.

For a small or medium ticket, aim for 1,200 to 2,000 words. Shorter is fine. Do not pad.

## The steps

Steps 1, 2 and 3 each end with a stop: show what you found and wait for the human.

### Step 1. Research. Stop until the human says "next".

Read the code the ticket touches. Report three things.

- **Current behaviour**, with a `file:line` for every claim. Check each claim by reading the code, not from a function name or a comment.
- **Every entry point that reaches the behaviour you will change.** Search for all callers, scheduled jobs and scripts that take the same input. A rule added on one path and missed on another is a common bug.
- **Open questions.** For each one, give the answer you recommend and say why.

Some questions belong to someone who is not in this session, such as a product manager or a tech lead. For each of those, draft a short message that proposes a default: "I will do X. The alternative is Y, which would cost Z. Tell me if you disagree." The human sends the message. You do not.

### Step 2. Risks. Stop for approval.

Use `.ticket-phases/references/risk-checklist.md`. For each material risk, explain its rating and how to detect the problem. If there are none, say so.

For each HIGH risk, state what a test must prove. If no test can do that, ask the human to approve a manual check.

### Step 3. Decisions and plan. Stop for approval.

Present three things.

- **Load-bearing decisions.** These are the choices a later session might undo if it did not know the reason. For each one, record the decision, the alternative you rejected, the reason and who decided. If the human chooses against your recommendation, say in one sentence what their choice costs, then record their choice.
- **The split into pull requests.** Give each pull request one purpose. Say which acceptance criteria and which risks it covers, and give the signature of each function it adds or changes, one line each, with no code. The project must be safe to release after each pull request, even if the later ones never merge.
- **Deferred items.** List what you are leaving out, and why.

### Step 4. Write the file.

Copy the structure of `discovery-template.md` (it is next to this file) into `discovery.md` in the ticket folder, and fill in every section. Use the system clock for the timestamp. Keep its `##` headings, so that a later session finds each section. Write one `### PR <number>` section for each pull request in the plan.

### Step 5. One plan review.

Spawn the `ticket-plan-review` subagent once with a fresh context. Give it only the path to `discovery.md` and wait for the full review. If that subagent cannot run independently, stop and explain why.

Give every finding one of three answers.

- **Fix.** The finding is right, and the fix stays inside what the human approved. Amend `discovery.md`.
- **Contest.** The finding is wrong. Show evidence the reviewer could have checked: a `file:line`, or a line of the plan or of a project document. "It was intentional" is not evidence.
- **Escalate.** The fix would change the scope, a load-bearing decision, a risk rating or the split into pull requests. Ask the human. Apply their decision everywhere in the plan, then record it.

Under `## Plan review` in `discovery.md`, record each finding and its answer, one line each. Write "None" if there were no findings. Record there, too, anything the reviewer could not check, and tell the human. The review runs once. Do not start a second reviewer.

### Step 6. Hand over.

Do not hand over while an escalated finding waits for the human. Then tell the human where `discovery.md` is and, in a few lines, how each finding of the plan review was answered. List each question that still waits for an answer, and say whether it blocks the work or only the release. The next step is `ticket-implement` for pull request 1, in a new session. Then stop. Do not start implementing.

## Rules

- The human runs git. You never stage, commit or switch branches.
- When you recommend something, name the options and say what each one costs.
