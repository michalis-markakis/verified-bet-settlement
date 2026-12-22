from dataclasses import replace
from decimal import Decimal as D

import pytest

from models import BetState
from wallet import Wallet


def placed():
    w = Wallet(D("100"))
    return w, w.place_bet(D("30"), D("2.50"))  # full payout 75.00


@pytest.mark.parametrize("amount", ["0.01", "20", "74.99"])
def test_pays_amount_and_closes_bet(amount):
    w, b = placed()
    c = w.cash_out(b, D(amount))
    assert w.balance == D("70") + D(amount)
    assert c == replace(b, state=BetState.CASHED_OUT)


@pytest.mark.parametrize("bad", ["75", "75.01", "0", "-1", "NaN", "Infinity", "10.001"])
def test_rejected_amount_leaves_the_bet_open(bad):
    w, b = placed()
    with pytest.raises(ValueError):
        w.cash_out(b, D(bad))
    assert w.balance == D("70")
    w.settle_bet(b, True)  # the customer must still be able to win this bet
    assert w.balance == D("145")


def test_limit_is_the_rounded_down_payout():
    w = Wallet(D("1"))
    b = w.place_bet(D("0.33"), D("1.55"))  # 0.5115 pays 0.51
    with pytest.raises(ValueError):
        w.cash_out(b, D("0.51"))
    w.cash_out(b, D("0.50"))
    assert w.balance == D("1.17")


def test_cannot_cash_out_twice_or_settle_after():
    w, b = placed()
    w.cash_out(b, D("20"))
    with pytest.raises(ValueError):
        w.cash_out(b, D("20"))
    with pytest.raises(ValueError):
        w.settle_bet(b, True)
    assert w.balance == D("90")


@pytest.mark.parametrize("won, balance", [(True, "145"), (False, "70")])
def test_cannot_cash_out_after_settle(won, balance):
    w, b = placed()
    w.settle_bet(b, won)
    with pytest.raises(ValueError):
        w.cash_out(b, D("20"))
    assert w.balance == D(balance)


def test_edited_odds_do_not_raise_the_limit():
    w, b = placed()
    with pytest.raises(ValueError):
        w.cash_out(replace(b, odds=D("100")), D("500"))
    assert w.balance == D("70")


def test_rejects_bet_from_another_wallet():
    _, b = placed()
    other = Wallet(D("5"))
    with pytest.raises(ValueError):
        other.cash_out(b, D("20"))
    assert other.balance == D("5")
