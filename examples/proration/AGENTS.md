# Agent notes for this repository

A small billing module for a SaaS product that charges for each seat, each month, in advance.

## Ticket files

Ticket files: `.ticket-phases/`

## How to run things

- Run the tests from the repository root: `python3 -m unittest`
- There is no linter. Keep lines under 100 characters.

## Rules for code

- Standard library only. Do not add a dependency.
- Money is a `Decimal`. Never use a `float`. Round with `billing.money.round_money`, once for each invoice line.
- Raise `ValueError` for bad input, with the bad value in the message.
- Tests live in `tests/`, use `unittest`, and build their data with `tests/helpers.py`.

## Never do

- Never commit, push or open a pull request. A human does that.
