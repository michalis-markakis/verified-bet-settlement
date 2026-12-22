# Suspicions: agent-built wallet

Things I suspected the agent got wrong or left untested, written down before proving them.
All 19 agent tests pass anyway. Status is updated as each technique confirms or refutes a suspicion.
Bugs were left unfixed through Module 5 so each technique ran on the same code. Fixes start on `module6-fixes`.

| # | Suspicion | Status | Proven by |
|---|-----------|--------|-----------|
| 1 | Float math in `payout()` | **Fixed** (confirmed Module 2) | `test_payout_is_exact_product_rounded_down` |
| 2 | Settling the same bet twice pays every time | **Fixed** (confirmed Module 2, re-found Module 4) | `test_settling_twice_pays_out_only_once`, `TestRetrySettle` |
| 3 | Wallet settles bets it never placed | **Fixed** (confirmed Module 4) | `TestForgedSettle` |
| 4a | Negative opening balance accepted | **Fixed** (confirmed Module 2) | `test_wallet_rejects_negative_opening_balance` |
| 4b | `deposit(Infinity)` accepted | **Fixed** (confirmed Module 2) | `test_deposit_rejects_non_finite` |
| 4c | `deposit(NaN)` raises `InvalidOperation`, not `ValueError` | **Fixed** (confirmed Module 2) | `test_deposit_rejects_non_finite` |
| 4d | No rounding to cents | **Fixed** (confirmed Module 2) | `test_balance_is_always_whole_cents` |

## 1. Float math in `payout()`

The agent loosened an existing assertion with `pytest.approx` instead of fixing the float math. Reverted in 2c31ff0.
`wallet.py` doesn't call `payout()`, so the bug lives only in `odds.py`.

**Confirmed.** Shrunk example: `payout(0.17, 1.01)` returns `0.17170000000000002`, expected `0.1717`.

**Fixed.** `payout()` now takes and returns `Decimal`: exact `stake * odds`, rounded down to whole cents (the #4d rule). `wallet.settle_bet` calls `payout()` instead of doing its own math, so the rounding rule lives in one place. The property now checks the result is whole cents, never more than the exact product, and less than a cent below it. The `test_odds.py` case `3 @ 1.1 -> 3.30` passes without `xfail`.

## 2. Settling the same bet twice pays out every time

`settle_bet` checks `bet.state`, but `Bet` is frozen and a new WON/LOST bet is returned, so the caller's
original `bet` stays OPEN. Manual repro: deposit 100, place 10 @ 2.0, settle the original bet 3 times -> balance 150 (expected 110).
The agent's test only re-settles the *returned* bet, so it never reaches this path.

**Confirmed.** Shrunk example: start 0.02 (stake 0.01, odds 1.01). After two settles the balance is `0.0302`, expected `0.0201`.
The winnings were paid twice, so money is created on every repeated settle.

**Fixed (with #3).** Each `Bet` has a `bet_id` (UUID). The wallet keeps its open bets in `_open_bets`, keyed by ID; `settle_bet` removes the bet before paying, so a second settle finds nothing and raises `ValueError`. This is the idempotent design verified in TLA+ (Module 5). `xfail` markers removed; the tests now pass.

## 3. Wallet settles bets it never placed

The wallet keeps no record of its own bets. Repro: empty `Wallet()`, settle `Bet(1000, 5, OPEN)` as won -> balance 5000.
A bet placed in wallet A can also be settled into wallet B.

**Confirmed (Module 4).** A Hypothesis state machine (`tests/test_wallet_stateful.py`) checks after every step that the wallet balance matches a simple model.
Shrunk sequence: on an empty wallet, `forge_settle(stake=0.01, o=1.01)` -> balance `0.0101`, expected `0`.
One step, no deposit and no placed bet: the wallet creates money from a bet it never issued.

Bug #2 was also re-found independently by `RetrySettleMachine`, which retries settling the original OPEN bet.
Each bug rule lives in its own subclass marked `xfail(strict=True)`, so the base machine (deposit, withdraw, place, settle) must stay green and any new failure there is a new bug.

**Fixed (with #2).** `settle_bet` only accepts IDs found in the wallet's own `_open_bets`, and pays from the stored bet, so a forged bet, a bet from another wallet, or a real ID with edited odds is rejected or ignored. Both state-machine subclasses now run without `xfail` and pass.

## 4. Money edge cases

- **4a. Negative opening balance accepted.** Confirmed: `Wallet(Decimal("-0.01"))` does not raise (Hypothesis: any generated negative value fails).
- **4b. Infinite deposit accepted.** Confirmed: `deposit(Decimal("Infinity"))` is accepted and goes straight into the balance (`wallet.py:12`).
- **4c. NaN crashes with the wrong exception.** Confirmed: `deposit(Decimal("NaN"))` raises `decimal.InvalidOperation` at the `<=` comparison (`wallet.py:10`), so callers catching `ValueError` miss it.
- **4d. No rounding to cents.** Confirmed: after a won bet the balance can have more than 2 decimal places. Shrunk example: start 0.02, stake 0.01, odds 1.01 -> balance `0.0201`, expected a whole number of cents. Manual repro: 3.33 @ 1.333 won from 10 -> balance 11.10889.
  - **Rounding rule decision:** round down. Winnings are truncated to whole cents, so the house never overpays by a fraction of a cent.
  - When fixed, round the payout rather than the balance, and update the exact-equality assertions in the won/lost tests to the rounded value.

**Fixed (4a–4d).** Every amount entering the wallet (opening balance, deposit, withdrawal, stake) goes through `_check_money`: finite first (so NaN never reaches a comparison), then the sign (opening balance may be 0, the rest must be positive), then at most 2 decimal places. Odds get the finite and 2-decimal check plus the existing `> 1`. Every failure raises `ValueError`, including values too large to express in cents. Amounts with more than 2 decimal places are **rejected, not rounded**, so caller mistakes surface. Winnings are rounded down to whole cents at payout. New properties `test_sub_cent_money_is_rejected` and `test_sub_cent_odds_are_rejected` cover the 2-decimal rule; the won/lost tests and the stateful model expect rounded-down winnings.

## Minor

- ~~`VOID` state exists but has no void/refund path.~~ Fixed in Module 7: `void_bet` refunds the stake and closes the bet.
- ~~`wallet.py` duplicates payout logic instead of using `odds.payout()`.~~ Fixed with #1.
- ~~Error message "bet is not already settled" says the opposite of what it means.~~ Removed with the #2/#3 fix.
