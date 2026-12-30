# ticket-phases

`ticket-phases` is a lightweight workflow for running multi-PR feature tickets with coding agents (Claude Code, Codex CLI, or any chat-based agent).

A ticket can span several PRs and days of review. By the time a teammate asks why you chose one approach over another, the discussion might be buried 60 turns back in a chat.

`ticket-phases` splits the work into **Discovery**, **Implement** and **Human Review**. Each phase starts in a fresh session.

## Core ideas

- **Pass decisions between sessions in Markdown.** Each session reads the files it needs alongside the current code. If a decision changes a later PR, the agent updates `discovery.md`.
- **Record rejected options so later sessions don't undo decisions.** `discovery.md` tracks load-bearing decisions along with what was rejected, why, and who agreed on it. Without the *why*, a fresh coding session can "simplify" the code and re-introduce a ruled-out approach.
- **Keep reviews independent.** Reviewers check the plan or diff without the author's chat history and are instructed to leave the repository unchanged.
- **Keep the engineer in the driver's seat.** The agent pauses at explicit checkpoints during discovery, escalates unplanned behaviour decisions instead of guessing, and leaves all `git` commits, branches, and PR creation to you.

## How the three phases work

| Phase | Runs | Reads | Writes |
|---|---|---|---|
| 1. `ticket-discovery` | Once per ticket | Ticket description + codebase | `discovery.md` |
| 2. `ticket-implement` | Fresh session per PR | `discovery.md` + `review-feedback.md` | Code, tests, `implementation-pr-<N>.md` |
| 3. `ticket-human-review` | Fresh session per review round | Plan, PR notes, relevant code and feedback | Review round, fixes, reply bullets, updated rules |

### Phase 1: Discovery (`ticket-discovery`)

The agent researches the change without writing code or tests. It pauses three times for your input.

1. **Research.** The agent traces the affected entry points, cites the code and flags open questions. If the PM or tech lead needs to decide, it drafts a message for you to send.
2. **Risks.** It rates material risks `HIGH` or `MODERATE` and explains how to check for each one.
3. **Decisions and PRs.** It proposes a split where each PR is safe to release on its own, even if the others never ship.

Once you approve the plan, the agent writes `discovery.md` with the decisions and function signatures. A fresh `ticket-plan-review` session checks it against the codebase once. The agent fixes mistakes, contests findings with evidence and escalates changes to scope, decisions, risk ratings or the PR split. It records each outcome in the plan.

### Phase 2: Implement (`ticket-implement`)

Start a fresh session for each PR. The agent checks the plan against the current code and reads `review-feedback.md`.

1. **Test the risky parts first.** For each `HIGH` risk, the agent writes a failing test before changing the code. If you approved a manual check during discovery, the agent records it in the handoff instead.
2. **Get an independent review.** After the agent implements the change and runs the suite, `ticket-diff-review` checks the diff, including uncommitted changes and new files. It looks for missed cases and asks whether a broken implementation would still pass.
3. **Follow up on findings.** The agent fixes, contests or escalates blocking findings. After a fix, it reruns the tests, requests another review and checks the fix against the original finding.
4. **Hand over the PR.** The agent records the changes, decisions, test results, review outcomes and open checks in `implementation-pr-<N>.md`, along with a draft commit message and PR description.

### Phase 3: Human Review (`ticket-human-review`)

Start a fresh session with your own questions about the diff or paste a teammate's comments. The agent reads `discovery.md` and `implementation-pr-<N>.md`, then checks the relevant code and tests.

- **“Why did we do this?”** The agent looks up decisions from both discovery and implementation. If the reason is missing, it says so. It answers your questions directly and drafts bullets for comments from teammates. You write and post the replies.
- **What needs to change?** The agent fixes bugs and missing tests, brings design choices back to you and records reusable conventions in `review-feedback.md` for future PRs.
- **When does the diff get reviewed again?** The agent requests another review if the round changes behaviour, a public interface, stored data, code that handles a `HIGH` risk, or the inputs or assertions of a `HIGH`-risk test. A private rename or formatting change alone doesn't need one.

The agent appends each round to `implementation-pr-<N>.md`.

## Quick start with BILL-142

The [starter](examples/proration/starter/) includes a small Python billing module and a sample ticket. You'll need Git 2.28+, Python 3.7+ and a directory where `billing-demo` doesn't already exist.

```sh
# run from the parent directory containing your ticket-phases clone
cp -R ticket-phases/examples/proration/starter billing-demo
cd billing-demo
git init -b main && git add -A && git commit -m "Billing module before BILL-142"
sh ../ticket-phases/install.sh claude .     # or: sh ../ticket-phases/install.sh codex .
```

Start each phase in a new session inside `billing-demo`. Include the input in the same message as the command. During discovery, say `next` when you're ready to move from research to risks.

| Claude Code | Codex CLI | Input |
|---|---|---|
| `/ticket-discovery BILL-142` | `$ticket-discovery BILL-142` | The ticket text is in `tickets/BILL-142.md`. |
| `/ticket-implement BILL-142 PR 1` | `$ticket-implement BILL-142 PR 1` | The base branch is `main`. |
| `/ticket-human-review BILL-142 PR 1` | `$ticket-human-review BILL-142 PR 1` | Paste your review comments. |

Create a branch before Phase 2 (`git checkout -b bill-142-pr-1`). You can review your own changes in Phase 3 before committing or opening a PR. The ticket files go in `.ticket-phases/BILL-142/`.

The [recorded walkthrough](examples/proration/README.md) covers discovery for the whole ticket, then implementation and human review for PR 1 of 3.

## Installing into your own repository

Run the command for your tool. You can install both in the same repository.

```sh
sh /path/to/ticket-phases/install.sh claude /path/to/your/repository
sh /path/to/ticket-phases/install.sh codex  /path/to/your/repository
```

**Set up `AGENTS.md` before you start.** Add your test command and project conventions. If you don't have this file, copy the [template](AGENTS.md) to the repository root. If you use Claude Code, you can add `@AGENTS.md` to a root-level `CLAUDE.md` to load the same instructions. See [when to do this](docs/tools.md#claude-code).

Start a new session at the repository root. Type `/ticket-discovery <ticket id>` in Claude Code or `$ticket-discovery <ticket id>` in Codex CLI and paste the ticket text. Both tools run plan and diff reviews automatically.

For other tools, use the five standalone prompts in [prompts.md](prompts.md). See [docs/tools.md](docs/tools.md) for setup, permissions and known limitations.

Installed tooling paths are added to `.git/info/exclude` so `git status` stays clean. Re-running `install.sh` with `--force` updates skills and reviewers without overwriting your customized files under `.ticket-phases/references/`.

The skills use `.ticket-phases/` by default. To change where they write ticket files, edit this line in `AGENTS.md`.

```text
Ticket files: `.ticket-phases/`
```

If you change the ticket folder, add the new path to `.git/info/exclude` to keep your ticket files local.

Shared references stay in `.ticket-phases/references/`. Tailor them to your codebase.
- `risk-checklist.md`: how severity is rated and which domain bugs are most expensive in your system.
- `review-feedback.md`: recurring conventions learned from human code reviews.
- `pr-handoff.md`: your team's format for commit messages and PR descriptions.

## Repository layout

```text
skills/          phase skills (discovery, implement, human-review) and Markdown templates
reviewers/       plan and diff reviewer prompts + tool wrappers
references/      starter templates for risk-checklist, review-feedback, and pr-handoff
AGENTS.md        project instructions template (imported by CLAUDE.md)
prompts.md       copy-paste prompts for editors/tools without custom skills
install.sh       POSIX installer
docs/tools.md    per-tool setup notes and known limitations
examples/        Python billing starter, ticket plan and recorded PR 1 walkthrough
```

## When to skip this & current limitations

- **Skip it for small tasks.** For a one-file bug fix or a 30-minute change, three sessions are unnecessary overhead. Just use a single chat.
- **Automated review complements human review.** The diff reviewer can catch ineffective tests and missed edge cases, but teammates still own architecture, naming, and domain fit.
- **Platform testing.** `install.sh` follows POSIX `sh` conventions and was tested on Linux with `dash` and `bash`.

## License

MIT. See `LICENSE`.
