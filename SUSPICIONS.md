# Suspicions: agent-built wallet (Module 1)

Things the agent got wrong or left untested. All 19 agent tests pass anyway.
To be proven with property-based, mutation and stateful testing in later modules.

1. **Agent loosened an existing assertion with `pytest.approx` instead of fixing float math in `payout()`.**
   Reverted in 2c31ff0. The float bug in `payout()` is still there; `wallet.py` just doesn't call it.

2. **Settling the same bet twice pays out every time.**
   `settle_bet` checks `bet.state`, but `Bet` is frozen and a new WON/LOST bet is returned; the caller's
   original `bet` stays OPEN. Repro: deposit 100, place 10 @ 2.0, settle the original bet 3 times -> balance 150 (expected 110).
   The agent's test only re-settles the *returned* bet, so it never hits this path.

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
