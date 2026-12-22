import pytest
from dataclasses import replace
from decimal import Decimal
from models import BetState
from wallet import Wallet


@pytest.fixture
def wallet() -> Wallet:
    w = Wallet()
    w.deposit(Decimal("100"))
    return w


def test_void_bet_refunds_stake(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("3"))
    voided = wallet.void_bet(bet)
    assert voided.state == BetState.VOID
    assert wallet.balance == Decimal("100")


def test_void_bet_preserves_bet_fields(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("3"))
    voided = wallet.void_bet(bet)
    assert (voided.bet_id, voided.stake, voided.odds) == (bet.bet_id, bet.stake, bet.odds)


def test_void_bet_twice_raises(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("2"))
    voided = wallet.void_bet(bet)
    with pytest.raises(ValueError, match="already"):
        wallet.void_bet(voided)
    assert wallet.balance == Decimal("100")


def test_void_after_settle_raises(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("2"))
    settled = wallet.settle_bet(bet, won=True)
    with pytest.raises(ValueError, match="already"):
        wallet.void_bet(settled)
    assert wallet.balance == Decimal("110")


def test_settle_after_void_raises(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("2"))
    wallet.void_bet(bet)
    with pytest.raises(ValueError, match="already"):
        wallet.settle_bet(bet, won=True)
    assert wallet.balance == Decimal("100")


def test_void_unknown_bet_raises(wallet: Wallet) -> None:
    other = Wallet()
    other.deposit(Decimal("50"))
    foreign = other.place_bet(Decimal("5"), Decimal("2"))
    with pytest.raises(ValueError, match="unknown"):
        wallet.void_bet(foreign)
    assert wallet.balance == Decimal("100")


def test_void_uses_wallet_record_not_caller_copy(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("2"))
    forged = replace(bet, stake=Decimal("1000"))
    wallet.void_bet(forged)
    assert wallet.balance == Decimal("100")
