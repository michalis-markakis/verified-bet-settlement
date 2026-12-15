import pytest
from decimal import ROUND_DOWN, Decimal
from hypothesis import given, strategies as st
from odds import payout
from wallet import Wallet
from models import Bet, BetState
from contextlib import suppress

BETS = [
    Bet(stake=Decimal("10.00"), odds=Decimal("2.00"), state=BetState.OPEN),
    Bet(stake=Decimal("5.50"),  odds=Decimal("3.50"), state=BetState.OPEN),
    Bet(stake=Decimal("20.00"), odds=Decimal("1.50"), state=BetState.OPEN),
    Bet(stake=Decimal("1.00"),  odds=Decimal("10.00"), state=BetState.OPEN),
    Bet(stake=Decimal("50.00"), odds=Decimal("1.10"), state=BetState.OPEN),
    Bet(stake=Decimal("7.25"),  odds=Decimal("4.00"), state=BetState.WON),
    Bet(stake=Decimal("15.00"), odds=Decimal("2.75"), state=BetState.LOST),
    Bet(stake=Decimal("100.00"), odds=Decimal("1.80"), state=BetState.OPEN),
    Bet(stake=Decimal("0.50"),  odds=Decimal("99.00"), state=BetState.OPEN),
    Bet(stake=Decimal("33.33"), odds=Decimal("3.00"), state=BetState.VOID),
]

CENT = Decimal("0.01")


def win(stake: Decimal, o: Decimal) -> Decimal:
    """Expected winnings: stake * odds, rounded down to whole cents."""
    return (stake * o).quantize(Decimal("0.01"), rounding=ROUND_DOWN)


money = st.decimals(min_value=Decimal("0.01"), max_value=Decimal("10000"), places=2)
odds = st.decimals(min_value=Decimal("1.01"), max_value=Decimal("100"), places=2)
action = st.tuples(
    st.sampled_from(["deposit", "withdraw", "bet", "settle"]),
    money,
    odds,
    st.sampled_from(BETS),
    st.booleans(),
)

@given(start=money, actions=st.lists(action, max_size=30))
def test_balance_never_negative(start: Decimal, actions: list[tuple[str, Decimal, Decimal, Bet, bool]]) -> None:
    w = Wallet(start)
    for kind, amount, o, bet, won in actions:
        with suppress(ValueError):
            if kind == "deposit":
                w.deposit(amount)
            elif kind == "withdraw":
                w.withdraw(amount)
            elif kind == "bet":
                w.place_bet(amount, o)
            else:
                w.settle_bet(bet, won)
        assert w.balance >= 0

@given(start=money, stake=money, o=odds)
def test_placing_bet_moves_exactly_the_stake(start: Decimal, stake: Decimal, o: Decimal) -> None:
    w = Wallet(start + stake)          # always enough funds
    before = w.balance
    w.place_bet(stake, o)
    assert w.balance == before - stake

@given(start=money, stake=money, o=odds)
def test_settling_twice_pays_out_only_once(start: Decimal, stake: Decimal, o: Decimal) -> None:
    w = Wallet(start + stake)
    before = w.balance
    bet = w.place_bet(stake, o)
    w.settle_bet(bet, True)
    with suppress(ValueError):
        w.settle_bet(bet, True)
    assert w.balance == before - stake + win(stake, o)

@given(stake=money, o=odds)
def test_payout_is_exact_product_rounded_down(stake: Decimal, o: Decimal) -> None:
    result = payout(stake, o)
    exact = stake * o
    assert result == result.quantize(CENT)    # whole cents
    assert result <= exact                    # never overpays
    assert exact - result < CENT              # underpays by less than a cent

negative_money = st.decimals(max_value=Decimal("-0.01"), places=2, allow_nan=False, allow_infinity=False)

@given(x=negative_money)
def test_wallet_rejects_negative_opening_balance(x: Decimal) -> None:
    with pytest.raises(ValueError):
        Wallet(x)

non_finite = st.sampled_from([Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity"), Decimal("sNaN")])

@given(amount=non_finite)
def test_deposit_rejects_non_finite(amount: Decimal) -> None:
    w = Wallet()
    with pytest.raises(ValueError):
        w.deposit(amount)

@given(amount=money, stake=money, o=odds)
def test_deposit_place_settle_won(amount: Decimal, stake: Decimal, o: Decimal) -> None:
    w = Wallet()
    w.deposit(amount + stake)
    bet = w.place_bet(stake, o)
    settled = w.settle_bet(bet, won=True)
    assert settled.state == BetState.WON
    assert settled.stake == stake
    assert settled.odds == o
    assert w.balance == amount + win(stake, o)


@given(amount=money, stake=money, o=odds)
def test_deposit_place_settle_lost(amount: Decimal, stake: Decimal, o: Decimal) -> None:
    w = Wallet()
    w.deposit(amount + stake)
    bet = w.place_bet(stake, o)
    settled = w.settle_bet(bet, won=False)
    assert settled.state == BetState.LOST
    assert settled.stake == stake
    assert settled.odds == o
    assert w.balance == amount


# Contrast with test_settling_twice_pays_out_only_once: this re-settles the *returned* (WON) bet,
# so the wallet rejects it and the test passes. It misses bug #2, which only shows when the
# caller's original OPEN bet is settled again. Same blind spot as the agent's own test.
@given(amount=money, stake=money, o=odds)
def test_resettling_returned_bet_is_rejected(amount: Decimal, stake: Decimal, o: Decimal) -> None:
    w = Wallet()
    w.deposit(amount + stake)
    bet = w.place_bet(stake, o)
    settled = w.settle_bet(bet, won=True)
    with suppress(ValueError):
        w.settle_bet(settled, won=True)
    assert w.balance == amount + win(stake, o)


@given(start=money, stake=money, o=odds)
def test_balance_is_always_whole_cents(start: Decimal, stake: Decimal, o: Decimal) -> None:
    w = Wallet(start + stake)
    bet = w.place_bet(stake, o)
    w.settle_bet(bet, True)
    assert w.balance == w.balance.quantize(CENT)


# Amounts and odds must have at most 2 decimal places: anything finer is rejected, not rounded.
sub_cent = st.decimals(min_value=Decimal("0.001"), max_value=Decimal("10000"), places=3).filter(
    lambda d: d != d.quantize(CENT)
)


@given(x=sub_cent)
def test_sub_cent_money_is_rejected(x: Decimal) -> None:
    with pytest.raises(ValueError):
        Wallet(x)
    w = Wallet(Decimal("20000"))
    with pytest.raises(ValueError):
        w.deposit(x)
    with pytest.raises(ValueError):
        w.withdraw(x)
    with pytest.raises(ValueError):
        w.place_bet(x, Decimal("2.00"))


@given(o=st.decimals(min_value=Decimal("1.001"), max_value=Decimal("100"), places=3).filter(
    lambda d: d != d.quantize(CENT)
))
def test_sub_cent_odds_are_rejected(o: Decimal) -> None:
    w = Wallet(Decimal("100"))
    with pytest.raises(ValueError):
        w.place_bet(Decimal("10.00"), o)
    assert w.balance == Decimal("100")
