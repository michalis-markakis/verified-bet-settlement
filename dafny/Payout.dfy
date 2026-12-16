// Money in integer cents, odds in hundredths (2.50 -> 250).
// Mirrors odds.payout(): stake x odds, rounded down to the cent.

method Payout(stake: nat, odds: nat) returns (p: nat)
  requires odds > 100                      // odds must be greater than 1.00
  ensures p * 100 <= stake * odds          // never pays more than exact
  ensures stake * odds < (p + 1) * 100     // rounds down by less than a cent
  ensures p >= stake                       // a winner gets at least the stake back
{
  p := stake * odds / 100;
}
