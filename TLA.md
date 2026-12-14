# Module 5: TLA+ model checking

TLA+ checks a design, not code. `wallet.py` has no queue or workers, so these specs model
a settlement design in which two workers receive the same bet. It is the distributed form
of bug #2 (double settlement) in `SUSPICIONS.md`.

## Rules

- `PaidAtMostOnce`: a bet is never paid twice.
- `PaidWhenDone`: once both workers finish, a won or void bet has been paid exactly once
  and a lost bet not at all.

## Results

| Design | Spec | Result |
|---|---|---|
| Check, pay, then mark | `tla/Settlement.tla` at `053c2c4` | Pays twice |
| Claim atomically, then pay, no crashes | `tla/Settlement.tla` at `63c967c` | Both rules hold |
| Claim atomically, then pay, with a crash | `tla/Settlement.tla` | Winner never paid |
| Idempotent credit, then mark, one crash | `tla/SettlementIdempotent.tla` | Both rules hold |

## Counterexamples

**Double payment.** W1 check, W1 pay, W2 check, W2 pay: 2 deposits.
W2 checked after the money had moved but before W1 marked the bet settled.

**Lost payment.** W1 check (claims the bet), W1 crashes, W2 check (sees settled, skips):
0 deposits. Claiming first prevents paying twice but can leave a winner unpaid.

**Is the pass real?** With the wallet's duplicate check (`~credited`) removed from the
idempotent spec, TLC reports 2 deposits again. The passing result depends on that guard.

## Assumptions

- The wallet checks the bet ID and credits in one atomic step (e.g. a unique constraint).
- Another worker receives the bet if one dies.
- At most one of the two workers dies.
- One bet, two workers, and the event result does not change (no resettlement).
