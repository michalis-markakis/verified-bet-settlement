# Module 6: Formal verification with Dafny

Hypothesis tries a few hundred inputs. Dafny proves a method meets its spec for every
input. These files model the wallet's money rules, not `wallet.py` itself: money is
integer cents and odds are hundredths (2.50 is 250). Checked with Dafny 4.11.0:
`dafny verify dafny/Payout.dfy dafny/Settle.dfy`.

## What is proved

| File | Method | Spec |
|---|---|---|
| `dafny/Payout.dfy` | `Payout` | Rounds down by less than a cent; a winner gets at least the stake back |
| `dafny/Settle.dfy` | `Settle` | Money is conserved; the bet leaves `open`; a winner is paid exactly `PayoutOf`, a loser nothing |
| `dafny/Settle.dfy` | `PlaceBet` | Stake moves from player to house; a new bet is recorded; existing bets are untouched |

The model has two accounts, the player and the house. With the player alone, "total money
is unchanged" is false: a win adds money to the wallet.

`requires id in open` covers bugs #2 and #3 in one line. A settled bet has left `open`, and
a bet that was never placed was never in it.

## Is the spec strong enough?

A body that never pays a winner keeps `player + house` unchanged, so conservation alone
would verify it. Hand-made mutants show each `ensures` line catches a bug the others miss:

| Mutant in `Settle` | Caught by |
|---|---|
| Never pays a winner | `won ==> player == old(player) + PayoutOf(...)` |
| Does not remove the bet (settle twice, #2) | `open == old(open) - {id}` |
| House pays the player and also keeps the money | conservation |

Removing `requires odds > 100` from `Payout` breaks `p >= stake`: at odds below 1.00 the
payout is less than the stake.

## Reviewing an AI-written spec

Claude Code wrote `PlaceBet` and its spec. The review covered only the `requires` and
`ensures` lines, not the body. The preconditions match `wallet.py`: positive stake, odds
above 1.00, enough balance. `requires id !in open` is what stops a placed bet from
overwriting an open one; no `ensures` line would. The spec says what is needed. The
conservation line is implied by the two balance lines but does no harm.

## Assumptions

- One player and one house; no `VOID` bets (`void_bet` was added later, in Module 7).
- Bet ids are integers chosen by the caller; `wallet.py` generates UUIDs.
- The model is written by hand and kept in step with `wallet.py` by review, not checked
  against it.
