# Module 7: What does an agent-built feature cost?

Five small wallet tasks, each run once with two Claude Code setups. Model: Claude Sonnet 5.5
(from the run logs). Costs are Claude Code's estimates at list price, not a bill.

- **full**: my normal setup, with everything I have installed
- **safe**: `--safe-mode`, which turns customizations off and keeps the built-in tools

## Result

Same pass rate, 56% lower cost.

| Task | Full | Safe | Full correct | Safe correct |
|---|---|---|---|---|
| `void_bet` | $0.1715 | $0.0500 | yes | yes |
| `open_exposure` | $0.1541 | $0.0702 | yes | yes |
| `max_stake` | $0.2050 | $0.0767 | yes | yes |
| `cash_out` | $0.2177 | $0.1022 | yes | yes |
| Exact fractional odds | $0.2292 | $0.1301 | yes | yes |
| **Total** | **$0.9776** | **$0.4291** | **5/5** | **5/5** |

"Correct" means it passes acceptance tests the agent never saw (`cost/acceptance/`) and the
tests already on `main`. The agent's own tests don't count.

## Where the money went

| | Full | Safe |
|---|---|---|
| Cache writes | $0.722 | $0.221 |
| Cache reads | $0.105 | $0.048 |
| Output | $0.150 | $0.160 |

Replying "OK" loaded 41,602 tokens with the full setup and 15,759 in safe mode. About 91% of
the saving is cache writes, mostly that startup context. Output cost was nearly the same.

Token count alone misleads: in a trial run, cache reads were 85% of the tokens and 12% of the
cost.

## The trap

A rejected cash-out must leave the bet open. Copying `settle_bet`, which removes the bet
first, would lose the customer's bet when the amount is invalid. The prompts did not mention
this. Both runs validated before removing the bet.

## Limits

- One run per cell, so small differences mean nothing.
- Every run passed, so the tasks were too easy to show a quality difference. This does not
  show that customizations never help.
- One small repo with no project instructions of its own. A real codebase needs its own test.
- The warm-up did not keep the startup context cached. Both setups paid to write it on every
  run.
- 7 of 10 runs had a scripted file edit blocked by the permission rules and had to retry
  another way, which added cost to both setups.

## Decision

Don't turn safe mode on for a team based on this. Repeat the test on real tasks in the real
setup, measuring cost and correctness together, and remove only the customizations that
don't earn their startup cost.

## Reproduce

`python3 cost/run.py` (finished runs are skipped; `--table` prints saved results).
The recorded runs were made before `cost/` was committed. On a rerun the hidden tests are in
git history, where an agent could find them.
