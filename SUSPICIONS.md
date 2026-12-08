# Suspicions: agent-built wallet (Module 1)

Things the agent got wrong or left untested. All 19 agent tests pass anyway.
To be proven with property-based, mutation and stateful testing in later modules.

1. **Agent loosened an existing assertion with `pytest.approx` instead of fixing float math in `payout()`.**
   Reverted in 2c31ff0. The float bug in `payout()` is still there; `wallet.py` just doesn't call it.

   #1 float payout: test_payout_matches_stake_times_odds
  payout(0.17, 1.01) = 0.17170000000000002, expected 0.1717

2. **Settling the same bet twice pays out every time.**
   `settle_bet` checks `bet.state`, but `Bet` is frozen and a new WON/LOST bet is returned; the caller's
   original `bet` stays OPEN. Repro: deposit 100, place 10 @ 2.0, settle the original bet 3 times -> balance 150 (expected 110).
   The agent's test only re-settles the *returned* bet, so it never hits this path.

   Confirmed by property test `test_settling_twice_pays_out_only_once`:
fails for all generated inputs (Hypothesis: "or any other generated value").
Minimal case: start=0.01, stake=0.01, odds=1.01 -> second settle_bet does not raise.

3. **Wallet settles bets it never placed.**
   The wallet keeps no record of its own bets. Repro: empty `Wallet()`, settle `Bet(1000, 5, OPEN)` as won -> balance 5000.
   A bet placed in wallet A can also be settled into wallet B.

4. **Money edge cases not handled.**
   - `Wallet(Decimal("-50"))` accepted: negative opening balance.
   - `deposit(Decimal("Infinity"))` accepted: infinite balance.
   - `deposit(Decimal("NaN"))` raises `InvalidOperation`, not `ValueError`.
   - No rounding to cents: 3.33 @ 1.333 won from 10 -> balance 11.10889.

Minor: `VOID` state exists but has no void/refund path; `wallet.py` duplicates payout logic instead of using `odds.payout()`;
error message "bet is not already settled" says the opposite of what it means.
Hypothesis found both bugs in one test:

Infinity gets accepted. The "Explanation" points at wallet.py:12, which is self.balance += amount: an infinite deposit goes straight into the balance. Hypothesis worked out that this line runs only in the failing cases, which saves you from tracing it yourself.
NaN crashes on line 10, because comparing NaN with <= raises InvalidOperation. Any caller that catches ValueError for bad input would miss this one.