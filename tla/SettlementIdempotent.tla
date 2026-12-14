---- MODULE SettlementIdempotent ----
EXTENDS Integers

(*--algorithm settlement
variables
    result \in {"won", "void", "lost"},  \* the event is already resolved
    settled = FALSE,                     \* has the bet been marked settled?
    credited = FALSE,                    \* wallet has already paid this bet ID
    deposits = 0,                        \* times money went into the wallet
    undeposited = 0,                     \* "undeposited" messages produced
    crashed = FALSE;                     \* assumption: at most one worker dies

define
    PaidAtMostOnce == deposits < 2
    AllDone == \A w \in 1..2 : pc[w] = "Done"
    PaidWhenDone == AllDone => deposits = (IF result = "lost" THEN 0 ELSE 1)
end define;

\* Two workers receive the same bet. Each label is one atomic step.
process worker \in 1..2
begin
Check:
    if settled then
        undeposited := undeposited + 1;
        goto Done;
    end if;
Pay:
    either
        \* idempotent credit: the wallet checks the bet ID and pays in one step
        if result /= "lost" /\ ~credited then
            deposits := deposits + 1;
            credited := TRUE;
        end if;
    or
        await ~crashed;
        crashed := TRUE;
        goto Done;      \* died before paying
    end either;
Mark:
    either
        settled := TRUE;
    or
        await ~crashed;
        crashed := TRUE;
        goto Done;      \* died after paying, before marking
    end either;
end process;
end algorithm; *)
====
