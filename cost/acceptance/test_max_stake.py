from decimal import Decimal as D

import pytest

from wallet import Wallet


def test_no_limit_by_default():
    w = Wallet(D("1000000"))
    w.place_bet(D("1000000"), D("2.00"))
    assert w.balance == 0


def test_stake_equal_to_limit_is_allowed():
    w = Wallet(D("100"), max_stake=D("50"))
    w.place_bet(D("50"), D("2.00"))
    assert w.balance == D("50")


def test_stake_above_limit_changes_nothing():
    w = Wallet(D("100"), max_stake=D("50"))
    with pytest.raises(ValueError):
        w.place_bet(D("50.01"), D("2.00"))
    assert w.balance == D("100")


def test_limit_is_per_bet_not_in_total():
    w = Wallet(D("100"), max_stake=D("50"))
    w.place_bet(D("50"), D("2.00"))
    w.place_bet(D("50"), D("2.00"))
    assert w.balance == 0


def test_limit_does_not_affect_deposit_or_withdraw():
    w = Wallet(D("0"), max_stake=D("50"))
    w.deposit(D("500"))
    w.withdraw(D("400"))
    assert w.balance == D("100")


@pytest.mark.parametrize("bad", ["0", "-1", "NaN", "Infinity", "1.001"])
def test_invalid_limit_is_rejected(bad):
    with pytest.raises(ValueError):
        Wallet(D("100"), max_stake=D(bad))
