// Two accounts: the player and the house. Money in cents, odds in hundredths.

function PayoutOf(stake: nat, odds: nat): nat
  requires odds > 100
{
  stake * odds / 100
}

class Book {
  var player: nat
  var house: nat
  var open: map<int, (nat, nat)>   // bet id -> (stake, odds)

  // Every open bet has valid odds.
  ghost predicate Valid()
    reads this
  {
    forall id :: id in open ==> open[id].1 > 100
  }

  method PlaceBet(id: int, stake: nat, odds: nat)
    requires Valid()
    requires stake > 0
    requires odds > 100
    requires player >= stake        // player can afford it
    requires id !in open            // id not already in use
    modifies this
    ensures Valid()
    ensures player + house == old(player + house)              // conservation
    ensures player == old(player) - stake
    ensures house == old(house) + stake
    ensures open == old(open)[id := (stake, odds)]
  {
    player := player - stake;
    house := house + stake;
    open := open[id := (stake, odds)];
  }

  method Settle(id: int, won: bool)
    requires Valid()
    requires id in open                                        // bugs #2 and #3
    requires won ==> house >= PayoutOf(open[id].0, open[id].1)
    modifies this
    ensures Valid()
    ensures player + house == old(player + house)              // conservation
    ensures open == old(open) - {id}                           // settled exactly once
    ensures won ==> player == old(player) + PayoutOf(old(open[id]).0, old(open[id]).1)
    ensures !won ==> player == old(player)
  {
    var bet := open[id];
    open := open - {id};
    if won {
      var p := PayoutOf(bet.0, bet.1);
      house := house - p;
      player := player + p;
    }
  }
}
