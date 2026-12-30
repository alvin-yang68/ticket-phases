# Review feedback rules

Record recurring review comments here so future implementations follow the same rules. The implementation skill reads it before it writes code. The human-review skill adds a rule to it when a reviewer makes a point about style, naming or a project convention.

## How to add a rule

Use this format. Write the rule in general terms, so that it applies to code the reviewer has never seen. Do not name the reviewer.

    ## <Short title that states the rule>

    **Rule:** <one sentence>

    **Why:** <one sentence>

    Before:

        <a few lines that break the rule>

    After:

        <the same lines, fixed>

When a rule has proved useful to more than one person, propose it for the project's shared `AGENTS.md` through a normal pull request.

---