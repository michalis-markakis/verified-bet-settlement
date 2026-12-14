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
    if result /= "lost" then
        deposits := deposits + 1;

    end if;
Mark:
    settled := TRUE;
end process;
end algorithm; *)
\* BEGIN TRANSLATION (chksum(pcal) = "872a9afd" /\ chksum(tla) = "b1339476")
VARIABLES pc, result, settled, deposits, undeposited

(* define statement *)
PaidAtMostOnce == deposits < 2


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
                     ELSE /\ pc' = [pc EXCEPT ![self] = "Pay"]
                          /\ UNCHANGED undeposited
               /\ UNCHANGED << result, settled, deposits >>

Pay(self) == /\ pc[self] = "Pay"
             /\ IF result /= "lost"
                   THEN /\ deposits' = deposits + 1
                   ELSE /\ TRUE
                        /\ UNCHANGED deposits
             /\ pc' = [pc EXCEPT ![self] = "Mark"]
             /\ UNCHANGED << result, settled, undeposited >>

Mark(self) == /\ pc[self] = "Mark"
              /\ settled' = TRUE
              /\ pc' = [pc EXCEPT ![self] = "Done"]
              /\ UNCHANGED << result, deposits, undeposited >>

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
