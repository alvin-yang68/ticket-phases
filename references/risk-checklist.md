# Risk checklist

The discovery skill reads this file when it lists the risks of a ticket. Edit it for your project. A short list that matches your system is more useful than a long general one.

## How to rate a risk

Rate a risk **HIGH** if at least one of these is true.

- **Silent.** The code returns a wrong result and raises no error. A customer or a later report may be the first sign of the error.
- **Hard to undo.** The wrong result is stored, sent or paid before anyone can stop it.
- **Many records.** One mistake affects many records or many users at the same time, for example in a scheduled job.
- **Another system relies on it.** Another team or another system consumes the result and trusts it.
- **Needs a manual check.** A person must verify something that an automated test cannot check.

Rate a risk **MODERATE** only when none of these is true. A typical MODERATE risk is a visible error that stops one request before it changes any data.

## What each rating requires

- **HIGH**: a test, written before the code, that fails when the risk happens. If no automated test can check whether the failure occurs, write down the check a person will do, and have the human approve it.
- **MODERATE**: a test, or one sentence that says why there is none.

## Classes of risk to look for

Go through this list for every ticket. Skip the classes that cannot apply, and add the ones that are specific to your system.

1. **Missing data treated as a real value.** A lookup returns zero, an empty list or `false` when the row is missing, and the code carries on. Ask: what does each lookup return when the key is not there?
2. **Another caller can bypass the rule.** A new rule is added to one function, and another caller, scheduled job, importer or admin tool reaches the same behaviour without it. Ask: who else changes this data?
3. **Boundaries.** Check the first and the last value of a range, an empty input, and a value exactly equal to a limit. Ask: does the range include its end?
4. **Dates and time zones.** A date is computed in one time zone and compared with a date stored in another. Ask: in which time zone is each date, and is there an hour of the day when the two disagree?
5. **Rounding and units.** Amounts are rounded at different steps, or one side uses cents and the other uses whole units. Ask: where exactly is each number rounded?
6. **A repeated request applies the same change twice.** A retry, a double click or a re-run job applies the same change two times. Ask: what happens if this runs again with the same input?
7. **Order of events.** Two changes arrive in the opposite order, or at the same moment. Ask: does the result depend on which one runs first?
8. **Old data.** Records that were stored before this change do not have the new field or do not follow the new rule. Ask: what does the new code do with a record from last year?
9. **Which users can read the data or perform the action.** A new field or a new action is available to a user who should not have it. Ask: who can call this, and what can they read?
10. **Only part of the ticket is released.** The first pull request is released and the second one follows a week later. Ask: is the system correct during that week?

## Example

| # | Risk | Rating | Why this rating | How to verify |
|---|---|---|---|---|
| R1 | A coupon code with a typo raises an error and the customer cannot finish checkout | MODERATE | The error is visible, it stops one order, and nothing is charged | An unknown code is rejected with an error that names the code |
| R2 | The nightly expiry job compares the expiry date in UTC, so coupons for customers east of UTC stay valid for some hours after their last day | HIGH | The job can leave expired coupons active without reporting an error. It processes every coupon | A coupon has expired for a customer east of UTC at a moment when their local date is past the coupon's last day but the UTC date is not |
