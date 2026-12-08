import pytest
from decimal import Decimal
from hypothesis import given, strategies as st
from odds import payout
from wallet import Wallet
from contextlib import suppress

money = st.decimals(min_value=Decimal("0.01"), max_value=Decimal("10000"), places=2)
odds = st.decimals(min_value=Decimal("1.01"), max_value=Decimal("100"), places=2)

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
    assert w.balance == before - stake + stake * o

@given(stake=money, o=odds)
def test_payout_matches_stake_times_odds(stake: Decimal, o: Decimal) -> None:
    result = payout(float(stake), float(o))
    assert Decimal(str(result)) == stake * o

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
