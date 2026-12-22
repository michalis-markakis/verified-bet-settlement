from dataclasses import replace
from decimal import Decimal as D

import pytest

from models import BetState
from wallet import Wallet


def placed():
    w = Wallet(D("100"))
    return w, w.place_bet(D("30"), D("2.50"))


def test_refunds_stake_and_keeps_bet_details():
    w, b = placed()
    v = w.void_bet(b)
    assert w.balance == D("100")
    assert v == replace(b, state=BetState.VOID)


def test_void_twice_refunds_once():
    w, b = placed()
    w.void_bet(b)
    with pytest.raises(ValueError):
        w.void_bet(b)
    assert w.balance == D("100")


def test_cannot_settle_after_void():
    w, b = placed()
    w.void_bet(b)
    with pytest.raises(ValueError):
        w.settle_bet(b, True)
    assert w.balance == D("100")


@pytest.mark.parametrize("won, balance", [(True, "145"), (False, "70")])
def test_cannot_void_after_settle(won, balance):
    w, b = placed()
    w.settle_bet(b, won)
    with pytest.raises(ValueError):
        w.void_bet(b)
    assert w.balance == D(balance)


def test_rejects_bet_from_another_wallet():
    _, b = placed()
    other = Wallet(D("5"))
    with pytest.raises(ValueError):
        other.void_bet(b)
    assert other.balance == D("5")


def test_edited_stake_is_ignored():
    w, b = placed()
    w.void_bet(replace(b, stake=D("9999")))
    assert w.balance == D("100")
