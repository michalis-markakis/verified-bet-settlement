---- MODULE Settlement ----
EXTENDS Integers

(*--algorithm settlement
variables
    result \in {"won", "void", "lost"},  \* the event is already resolved
    settled = FALSE,                     \* has the bet been settled?
    deposits = 0,                        \* times money went into the wallet
    undeposited = 0;                     \* "undeposited" messages produced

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
    else
         settled := TRUE;
    end if;
Pay:
    either
        if result /= "lost" then
            deposits := deposits + 1;
        end if;
    or
        goto Done;  \* crash: claimed the bet, died before paying
    end either;
end process;
end algorithm; *)
\* BEGIN TRANSLATION (chksum(pcal) = "ed7b8622" /\ chksum(tla) = "f664b256")
VARIABLES pc, result, settled, deposits, undeposited

(* define statement *)
PaidAtMostOnce == deposits < 2
AllDone == \A w \in 1..2 : pc[w] = "Done"
PaidWhenDone == AllDone => deposits = (IF result = "lost" THEN 0 ELSE 1)


vars == << pc, result, settled, deposits, undeposited >>

ProcSet == (1..2)

Init == (* Global variables *)
        /\ result \in {"won", "void", "lost"}
        /\ settled = FALSE
        /\ deposits = 0
        /\ undeposited = 0
        /\ pc = [self \in ProcSet |-> "Check"]

Check(self) == /\ pc[self] = "Check"
               /\ IF settled
                     THEN /\ undeposited' = undeposited + 1
                          /\ pc' = [pc EXCEPT ![self] = "Done"]
                          /\ UNCHANGED settled
                     ELSE /\ settled' = TRUE
                          /\ pc' = [pc EXCEPT ![self] = "Pay"]
                          /\ UNCHANGED undeposited
               /\ UNCHANGED << result, deposits >>

Pay(self) == /\ pc[self] = "Pay"
             /\ \/ /\ IF result /= "lost"
                         THEN /\ deposits' = deposits + 1
                         ELSE /\ TRUE
                              /\ UNCHANGED deposits
                   /\ pc' = [pc EXCEPT ![self] = "Done"]
                \/ /\ pc' = [pc EXCEPT ![self] = "Done"]
                   /\ UNCHANGED deposits
             /\ UNCHANGED << result, settled, undeposited >>

worker(self) == Check(self) \/ Pay(self)

(* Allow infinite stuttering to prevent deadlock on termination. *)
Terminating == /\ \A self \in ProcSet: pc[self] = "Done"
               /\ UNCHANGED vars

Next == (\E self \in 1..2: worker(self))
           \/ Terminating

Spec == Init /\ [][Next]_vars

Termination == <>(\A self \in ProcSet: pc[self] = "Done")

\* END TRANSLATION 
====
