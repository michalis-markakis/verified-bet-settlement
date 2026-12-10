# Mutation testing: agent-built wallet

Tool: mutmut 3.x, mutating `wallet.py` and `odds.py`. Config in `setup.cfg`.
Bugs from `SUSPICIONS.md` are still unfixed on purpose, so every run below is against the same buggy code.

## Score history

| Run | Killed / total | Score | What changed |
|-----|----------------|-------|--------------|
| A | 48 / 79 | 60.8% | Agent's tests only (`test_wallet.py`, `test_odds.py`) |
| B | 48 / 79 | 60.8% | + property tests (`test_wallet_properties.py`): no extra kills |
| C | 62 / 79 | 78.5% | + `match=` on `pytest.raises`, returned bet's `stake`/`odds` asserted |
| D | 64 / 79 | 81.0% | + test that deposits into a non-empty wallet |
| E | 60 / 66 | 90.9% | `string.wrap` mutants disabled (decision below) |
| F | 66 / 66 | 100% | + boundary tests (whole-balance bet and withdrawal, odds between 1 and 2), `match=` in `test_odds.py` |

## Three survivors and why they lived

| Mutant | Change | Why no test caught it | Killed by |
|--------|--------|-----------------------|-----------|
| `settle_bet_14` | Lost bet returned with `stake=None` | Tests checked the returned bet's `.state` only, never its stake or odds | Asserting `settled.stake` and `settled.odds` |
| `deposit_7` | `balance += amount` became `balance = amount` | Every deposit test started from an empty wallet, where `0 + x == x`. Hypothesis generators also started from zero | `test_deposit_accumulates` |
| `place_bet_9` | `stake > balance` became `stake >= balance` | No test bet exactly the whole balance | `test_place_bet_whole_balance` |

## Decision: no hard-coded error text

mutmut's `string.wrap` mutants turn `"insufficient funds"` into `"XXinsufficient fundsXX"`.
Killing them means asserting the exact message, which makes tests brittle: error text is for people and should be free to change.
Tests check *which* error was raised with a short substring (`match="positive"`, `match="greater than 1"`), which still kills the `ValueError(None)` mutants.
`string.wrap` is disabled in `setup.cfg`. This removes 13 mutants from the total, so runs E and F are not directly comparable to A–D.

Note: `match=` uses `re.search`, so a substring pattern still matches a wrapped message. That is why the wrap mutants survived run C and D.

## Findings

1. **Property tests and mutation testing found different problems.** The property tests confirmed 6 real bugs that all agent tests missed, and they killed zero extra mutants (run B). Mutation testing gave no sign of those bugs, but it found weak assertions and missed boundaries in both the agent's tests and my own property tests.
2. **The surviving mutants clustered at boundaries the tests skipped:** a non-empty starting balance, a stake equal to the balance, and odds between 1 and 2. Random generation did not reach them either, because the generators were not aimed at those edges.
3. **100% killed does not mean correct.** Run F kills every mutant, and the wallet still double-settles, settles bets it never placed, accepts negative and infinite balances, and doesn't round to cents (see `SUSPICIONS.md`). Mutation score measures how sensitive the tests are to the code as written. It says nothing about whether the code does the right thing.

## Reproduce

```bash
rm -rf mutants
mutmut run
mutmut results
```
