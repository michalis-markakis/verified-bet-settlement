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
\* BEGIN TRANSLATION (chksum(pcal) = "4ba65456" /\ chksum(tla) = "e88255c0")
VARIABLES pc, result, settled, credited, deposits, undeposited, crashed

(* define statement *)
PaidAtMostOnce == deposits < 2
AllDone == \A w \in 1..2 : pc[w] = "Done"
PaidWhenDone == AllDone => deposits = (IF result = "lost" THEN 0 ELSE 1)


vars == << pc, result, settled, credited, deposits, undeposited, crashed >>

ProcSet == (1..2)

Init == (* Global variables *)
        /\ result \in {"won", "void", "lost"}
        /\ settled = FALSE
        /\ credited = FALSE
        /\ deposits = 0
        /\ undeposited = 0
        /\ crashed = FALSE
        /\ pc = [self \in ProcSet |-> "Check"]

Check(self) == /\ pc[self] = "Check"
               /\ IF settled
                     THEN /\ undeposited' = undeposited + 1
                          /\ pc' = [pc EXCEPT ![self] = "Done"]
                     ELSE /\ pc' = [pc EXCEPT ![self] = "Pay"]
                          /\ UNCHANGED undeposited
               /\ UNCHANGED << result, settled, credited, deposits, crashed >>

Pay(self) == /\ pc[self] = "Pay"
             /\ \/ /\ IF result /= "lost" /\ ~credited
                         THEN /\ deposits' = deposits + 1
                              /\ credited' = TRUE
                         ELSE /\ TRUE
                              /\ UNCHANGED << credited, deposits >>
                   /\ pc' = [pc EXCEPT ![self] = "Mark"]
                   /\ UNCHANGED crashed
                \/ /\ ~crashed
                   /\ crashed' = TRUE
                   /\ pc' = [pc EXCEPT ![self] = "Done"]
                   /\ UNCHANGED <<credited, deposits>>
             /\ UNCHANGED << result, settled, undeposited >>

Mark(self) == /\ pc[self] = "Mark"
              /\ \/ /\ settled' = TRUE
                    /\ pc' = [pc EXCEPT ![self] = "Done"]
                    /\ UNCHANGED crashed
                 \/ /\ ~crashed
                    /\ crashed' = TRUE
                    /\ pc' = [pc EXCEPT ![self] = "Done"]
                    /\ UNCHANGED settled
              /\ UNCHANGED << result, credited, deposits, undeposited >>

worker(self) == Check(self) \/ Pay(self) \/ Mark(self)

(* Allow infinite stuttering to prevent deadlock on termination. *)
Terminating == /\ \A self \in ProcSet: pc[self] = "Done"
               /\ UNCHANGED vars

Next == (\E self \in 1..2: worker(self))
           \/ Terminating

Spec == Init /\ [][Next]_vars

Termination == <>(\A self \in ProcSet: pc[self] = "Done")

\* END TRANSLATION 
====
