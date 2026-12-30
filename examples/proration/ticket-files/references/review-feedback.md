# Review feedback rules

Record recurring review comments here so future implementations follow the same rules. The implementation skill reads it before it writes code. The human-review skill adds a rule to it when a reviewer makes a point about style, naming or a project convention.

The three rules below are a starting set. The implementation skill instructs the agent to follow these rules, so delete the ones your team does not want.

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

## Give a boolean a name that explains what `True` means

**Rule:** Use a name such as `is_overdue` that tells the reader what the value represents.

**Why:** A reader should not need to open the function to learn what `True` means.

Before:

    def send_reminder(user, flag):
        if flag:
            ...

After:

    def send_reminder(user, is_overdue):
        if is_overdue:
            ...

## Use comments to explain why the code does something

**Rule:** Add a comment when a reader could understand what the code does but would have to guess why.

**Why:** A comment that repeats the code goes out of date and tells the reader nothing new.

Before:

    # add one to the line number
    line_number += 1

After:

    # The import includes a header row, so the first record is on line 2.
    line_number += 1

## An error message names the bad value and what was expected

**Rule:** When you raise an error for bad input, say in the message what you received and what you accept. Leave the value out when it could be a password, a token or personal data.

**Why:** The person who reads the log can then fix the input without opening the code.

Before:

    raise ValueError("invalid status")

After:

    raise ValueError(f"unknown status {status!r}; expected one of {sorted(STATUSES)}")

## Name a test value by what it means, and derive it from what it depends on

**Rule:** When a test relies on how a literal relates to other data, such as days left before a
boundary, give it a name that states the relationship and compute it from that data.

**Why:** A reader should not have to count days or look up a default to see why the test
expects its result. A derived value also stays correct when the data it depends on changes.

Before:

    invoice = proration_invoice(subscription, "team", date(2027, 3, 29))
    ...
    proration_invoice(subscription, "team", date(2027, 4, 1))

After:

    CHANGE_DATE_3_DAYS_LEFT = DEFAULT_PERIOD_END - timedelta(days=3)

    invoice = proration_invoice(subscription, "team", CHANGE_DATE_3_DAYS_LEFT)
    ...
    proration_invoice(subscription, "team", DEFAULT_PERIOD_END)
