# Verified Bet Settlement

An AI coding agent built a small betting wallet in Python and wrote 19 tests for it. All 19
passed. The code still had seven bugs, including one that paid a winning bet every time it
was settled.

This repo shows how each bug was found and fixed, using property-based testing, mutation
testing, stateful testing, TLA+ and Dafny.

## Bugs the agent's tests missed

| Bug | Found by | Smallest failing case |
|---|---|---|
| Settling the same bet twice pays twice | Property test, again by stateful test | Start with 0.02, bet 0.01 at 1.01, settle twice: 0.0302 instead of 0.0201 |
| Wallet settles bets it never placed | Stateful test | Empty wallet, settle a made-up bet: balance goes from 0 to 0.0101 |
| Float math in `payout()` | Property test | `payout(0.17, 1.01)` gives 0.17170000000000002 |
| Balances not in whole cents | Property test | 0.02 becomes 0.0201 after one win |
| Negative opening balance accepted | Property test | `Wallet(Decimal("-0.01"))` |
| Infinite deposit accepted | Property test | `deposit(Decimal("Infinity"))` |
| `NaN` deposit raises the wrong exception | Property test | `InvalidOperation` instead of `ValueError` |

The agent did test double settlement, but it re-settled the *returned* bet. The original bet
object still said OPEN, and settling that one paid again.

All seven are fixed. Each was suspected in review first, then proven: [SUSPICIONS.md](SUSPICIONS.md).

## What each technique added

| Technique | Result | Details |
|---|---|---|
| Property-based testing (Hypothesis) | Confirmed 6 of the 7 bugs | [SUSPICIONS.md](SUSPICIONS.md) |
| Mutation testing (mutmut) | Agent's tests killed 60.8% of mutants; the final suite kills 100% | [MUTATION.md](MUTATION.md) |
| Stateful testing (Hypothesis) | Found the 7th bug in one step | [SUSPICIONS.md](SUSPICIONS.md) |
| Model checking (TLA+) | Found a double payment in a two-worker design, then a lost payment in the first fix | [TLA.md](TLA.md) |
| Formal verification (Dafny) | Proved that settling conserves money and pays winners exactly, in a model of the wallet | [DAFNY.md](DAFNY.md) |
| Agent cost measurement | Same pass rate, 56% lower cost without customizations, on five small tasks | [COST.md](COST.md) |

**About the mutation score.** Like for like, it went from 60.8% to 81.0%. The final 100% also
leaves out 13 mutants that only changed error text. The suite reached 100% while all seven
bugs were still in the code: the score measures how sensitive the tests are, not whether the
code is right.

## The race TLA+ found

`wallet.py` has no workers or queue, so this is a model of a larger design in which two
workers receive the same bet.

1. **Check, pay, then mark as settled:** both workers check before either marks. Paid twice.
2. **Claim the bet first, then pay:** a worker claims the bet and crashes. The winner is never paid.
3. **Credit once per bet ID, then mark:** holds with two workers and one crash.

## Limits

- The TLA+ and Dafny models are written by hand and kept in step with the code by review.
  They are not checked against `wallet.py`.
- The cost comparison is one run per task on five easy tasks.
- This is a learning project on a small wallet, not production code.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pytest
.venv/bin/mypy .
.venv/bin/mutmut run
dafny verify dafny/Payout.dfy dafny/Settle.dfy
```

The TLA+ specs in `tla/` run with the TLA+ extension for VS Code: parse the module, then
check the model with TLC.

## Layout

| Path | What it is |
|---|---|
| `wallet.py`, `odds.py`, `models.py` | The wallet |
| `tests/` | The agent's tests, plus property and stateful tests |
| `tla/`, `dafny/` | Specs and proofs |
| `cost/` | Agent cost experiment: tasks, hidden tests, results |
