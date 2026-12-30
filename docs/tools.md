# Setup and known problems for each tool

Use this guide to install `ticket-phases` and check what your tool lets a reviewer do.

Each section separates what we tested from what the vendor documents.

- **Run by us** covers Claude Code 2.1.336 and Codex CLI 0.177.4 on Linux in a container in December 2026.
- **From the vendor's documentation** covers behaviour we didn't test. Check the linked docs for your version.

Run `install.sh` from your `ticket-phases` checkout. Pick Claude Code or Codex CLI, or install both in the same repository. For other tools, use the [standalone prompts](../prompts.md).

## Claude Code

Install with `sh install.sh claude <your repository>`.

| What | Where it goes | How you use it |
|---|---|---|
| Skills | `.claude/skills/ticket-*/SKILL.md` | Type `/ticket-discovery`, `/ticket-implement` or `/ticket-human-review` |
| Reviewers | `.claude/agents/ticket-plan-review.md` and `ticket-diff-review.md` | The skills start them as subagents |

**Run by us**

- The three skills appear as slash commands, and the two reviewers appear as subagents, in a session started in the repository.
- The skills also work in the non-interactive mode, `claude -p "/ticket-discovery ..."`. The example in `examples/proration/` was run this way, with one command for each human turn and `--resume` to continue a session.
- The skills have `disable-model-invocation: true`. Only you can start them. The agent cannot decide to start a phase by itself.
- In our setup, Claude Code loaded `AGENTS.md` automatically. The repository had no `CLAUDE.md`.
- The diff reviewer found the uncommitted edits and the untracked test file using `git status` and `git diff`. It named the base branch in its answer. Across six reviews, we saw no commands that wrote to the repository.
- We ran the current reviewer against the example at two points. It flagged the missing paid add-on test at the first review (`FAIL`) and returned `PASS` after the fix.

**From the vendor's documentation**

- **Check which instructions Claude loads.** By default, a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in your working directory or above it takes precedence over `AGENTS.md`. To share the same instructions with Codex, add `@AGENTS.md` to your repository's root `CLAUDE.md`. See [how Claude loads project instructions](https://code.claude.com/docs/en/memory#when-claude-code-reads-agents-md).
- The [custom subagents](https://code.claude.com/docs/en/sub-agents) used for plan and diff reviews start with a fresh context.
- **The two reviewers have different permissions.** The plan reviewer can only read and search files. The diff reviewer also has `Bash` to run `git diff` and `git status`. That gives it the ability to write files even though its instructions forbid edits.
- `omitClaudeMd: true` keeps user, project and local `CLAUDE.md` files out of the reviewers’ initial context. Both reviewers read the root `AGENTS.md` themselves.
- Start a new session after you edit `AGENTS.md` or `CLAUDE.md`, so that the tool loads the current versions.

**Choose a different model for diff reviews**

The reviewer normally uses the same model as your session. To use a different model for diff reviews, add these two lines to the existing YAML block at the top of `.claude/agents/ticket-diff-review.md` in your repository.

```yaml
model: opus
effort: high
```

We used these settings for the [BILL-142 diff review](../examples/proration/PROMPTS_USED.md). If you upgrade with `--force`, reapply them afterwards.

## Codex CLI

Install with `sh install.sh codex <your repository>`.

| What | Where it goes | How you use it |
|---|---|---|
| Skills | `.agents/skills/ticket-*/SKILL.md` | Type `$ticket-discovery`, `$ticket-implement` or `$ticket-human-review`. You can also select a skill with `/skills`. |
| Reviewer agents | `.codex/agents/ticket-plan-review.toml` and `ticket-diff-review.toml` | The skills start reviews automatically |
| Reviewer instructions | `.ticket-phases/reviewers/` | Each agent reads its review instructions here |

Start a new Codex session at the repository root after installing. For an existing installation, save any edits to skills or reviewers before upgrading with `sh install.sh --force codex <your repository>`. The installer preserves your reference files and ticket history.

If a reviewer cannot start, the skill stops and reports why. Check that subagents are enabled, the project is trusted and both reviewer files in `.codex/agents/` are present. Restart Codex after changing the setup.

### Verification and limitations

**Run by us**

- Codex finds the three skills in `.agents/skills/` and reads the repository's `AGENTS.md`.
- On BILL-142, Codex completed the research step and paused for human input. We used Claude Code for the [recorded walkthrough](../examples/proration/README.md).
- On a separate test ticket, discovery and implementation each started a reviewer and returned its findings. The plan reviewer caught an incorrect limit in the plan. The diff reviewer caught a test that never exercised the limit.
- Our container blocked sandboxed commands with `bwrap: No permissions to create a new namespace`. Even file reads failed. Our successful reviews used approved commands outside the sandbox. We did not verify reviews inside a working Codex sandbox.

**From the vendor's documentation**

- [Codex subagents](https://developers.openai.com/codex/subagents/) inherit the session's permissions. The reviewers are instructed to leave the repository unchanged.
- Codex loads [project instructions](https://developers.openai.com/codex/guides/agents-md/) from the repository root down to your working directory. It reads one instruction file per directory, preferring `AGENTS.override.md` over `AGENTS.md`. The combined size limit defaults to 32 KiB (`project_doc_max_bytes`).
- To use `CLAUDE.md` as a fallback where neither file exists, add it to `project_doc_fallback_filenames`.

## Cursor / Grok Build

Not run by us. Use `prompts.md`.

**From the vendor's documentation**

- The [Grok Build Agents Window](https://docs.grok.com/build/agents-window/skills) reads project skills from `.agents/skills/` and `.cursor/skills/`, and recognises `.claude/skills/` for compatibility.
- The editor reads [subagents](https://docs.grok.com/build/agents-window/subagents) from `.cursor/agents/` and `.claude/agents/` and supports `readonly: true`. The `grok` terminal UI uses `.grok/agents/` for project subagents.

If you try the Claude Code installation in the editor, check the permissions it gives each reviewer.

## GitHub Copilot

Not run by us. Use `prompts.md`.

**From the vendor's documentation**

- [Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) reads project skills from `.github/skills/`, `.claude/skills/` and `.agents/skills/`.
- A [custom agent](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli) in `.github/agents/` receives repository instructions by default when you select it yourself. When it runs as a subagent, set `include-custom-instructions: true` to pass those instructions along.
- Copilot ignores [unrecognised tool names](https://docs.github.com/en/copilot/reference/custom-agents-configuration). Check which tools the reviewer can actually use.

## Problems that apply to every tool

- **A reviewer with editing tools can ignore an instruction to leave files unchanged.** Telling a reviewer not to edit is different from giving it no tool that can edit. Check whether your tool actually removes the reviewer's editing permissions.
- **There is no skills folder that every tool reads.** The installer copies skills to the directory that each supported tool reads.
- **Instruction files in sub-folders load differently in each tool.** Put the rules that must always apply in the root `AGENTS.md` or in a skill.
- **A sandbox can fail to start inside a container.** See the Codex section above.
- **The cost of a long conversation depends on the tool.** Tools reduce it with a cache of text the model has already processed, and with summaries of older messages. Both depend on the tool and on your plan. A new session for each phase lets you choose what the next phase reads.
- **Ticket files outside the repository.** A sandboxed tool may refuse to write to a folder outside the repository. Keep the default `.ticket-phases/` folder, or give the tool access to the other folder.

## Useful links

- AGENTS.md: https://agents.md
- Agent Skills specification: https://agentskills.io/specification
- Claude Code documentation: https://code.claude.com/docs/en/
- Codex sandbox requirements: https://developers.openai.com/codex/concepts/sandboxing#prerequisites
