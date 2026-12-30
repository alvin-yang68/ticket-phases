# Pull request handoff

The implementation skill follows this file when it drafts a commit message and a pull request description. The human edits the drafts, commits the changes and opens the pull request. Edit this file to match how your team writes these.

## Commit message

- Start the first line with the ticket id and a verb such as "Add" or "Fix". Keep the whole line to 72 characters or fewer.
- Leave one empty line. Then say why the change was needed, in one to three sentences.
- Do not list the files. The diff already shows them.

Example:

    SHOP-88 Reject expired coupons at checkout

    Checkout applied any coupon that existed, including expired ones.
    The expiry date is now checked in the customer's time zone.

## Pull request description

Write three to six short bullets (with no headings). A reviewer should understand the change in under a minute.

- Use one bullet for each change in behaviour.
- Explain why the change was needed and include the ticket id or a link.
- How it was tested: name the tests that cover the risky parts.
- Anything the reviewer should look at closely.

Omit discarded approaches unless they explain a limitation the reviewer needs to understand. Leave out decisions that did not affect the code.

Example:

    - Checkout now rejects a coupon after its last valid day (SHOP-88).
    - "Last valid day" ends at midnight in the customer's time zone, not in UTC.
    - Tests: `test_coupon_expires_at_local_midnight` uses a time at which the two dates differ.
    - Please check the change to the nightly expiry job. It now uses the same date helper as checkout.

## Review request

Write two or three lines: what the pull request does, how large it is, and what you want the reviewer to check first.

Example:

    SHOP-88 pull request 1 of 2 is ready: checkout rejects expired coupons.
    About 60 lines plus tests. Please check how the nightly job calculates the customer's local date.
