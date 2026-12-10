import pytest
from decimal import Decimal
from models import BetState
from wallet import Wallet


@pytest.fixture
def wallet() -> Wallet:
    w = Wallet()
    w.deposit(Decimal("100"))
    return w


# --- deposit ---

def test_deposit_increases_balance() -> None:
    w = Wallet()
    w.deposit(Decimal("50"))
    assert w.balance == Decimal("50")


def test_deposit_accumulates() -> None:
    w = Wallet()
    w.deposit(Decimal("30"))
    w.deposit(Decimal("20"))
    assert w.balance == Decimal("50")


def test_deposit_zero_raises() -> None:
    with pytest.raises(ValueError, match="positive"):
        Wallet().deposit(Decimal("0"))


def test_deposit_negative_raises() -> None:
    with pytest.raises(ValueError, match="positive"):
        Wallet().deposit(Decimal("-10"))


# --- withdraw ---

def test_withdraw_decreases_balance(wallet: Wallet) -> None:
    wallet.withdraw(Decimal("30"))
    assert wallet.balance == Decimal("70")


def test_withdraw_zero_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="positive"):
        wallet.withdraw(Decimal("0"))


def test_withdraw_negative_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="positive"):
        wallet.withdraw(Decimal("-5"))


def test_withdraw_exact_balance(wallet: Wallet) -> None:
    wallet.withdraw(Decimal("100"))
    assert wallet.balance == Decimal("0")


def test_withdraw_insufficient_funds_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="insufficient funds"):
        wallet.withdraw(Decimal("200"))


# --- place_bet ---

def test_place_bet_returns_open_bet(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("2.5"))
    assert bet.state == BetState.OPEN
    assert bet.stake == Decimal("10")
    assert bet.odds == Decimal("2.5")


def test_place_bet_deducts_stake(wallet: Wallet) -> None:
    wallet.place_bet(Decimal("20"), Decimal("2"))
    assert wallet.balance == Decimal("80")


def test_place_bet_zero_stake_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="positive"):
        wallet.place_bet(Decimal("0"), Decimal("2"))


def test_place_bet_negative_stake_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="positive"):
        wallet.place_bet(Decimal("-5"), Decimal("2"))


def test_place_bet_odds_too_low_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="greater than 1"):
        wallet.place_bet(Decimal("10"), Decimal("1"))


def test_place_bet_whole_balance(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("100"), Decimal("2"))
    assert bet.state == BetState.OPEN
    assert wallet.balance == Decimal("0")


def test_place_bet_insufficient_funds_raises(wallet: Wallet) -> None:
    with pytest.raises(ValueError, match="insufficient funds"):
        wallet.place_bet(Decimal("200"), Decimal("2"))


# --- settle_bet ---

def test_settle_bet_won_credits_payout(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("3"))
    settled = wallet.settle_bet(bet, won=True)
    assert settled.state == BetState.WON
    assert wallet.balance == Decimal("120")  # 100 - 10 + (10 * 3)


def test_settle_bet_lost_no_payout(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("3"))
    settled = wallet.settle_bet(bet, won=False)
    assert settled.state == BetState.LOST
    assert wallet.balance == Decimal("90")


def test_settle_bet_already_settled_raises(wallet: Wallet) -> None:
    bet = wallet.place_bet(Decimal("10"), Decimal("2"))
    settled = wallet.settle_bet(bet, won=True)
    with pytest.raises(ValueError, match="not.*open|already"):
        wallet.settle_bet(settled, won=True)


@pytest.mark.parametrize("stake,odds,expected_balance", [
    (Decimal("10"), Decimal("2"), Decimal("110")),   # win: 100 - 10 + 20
    (Decimal("50"), Decimal("1.5"), Decimal("125")), # win: 100 - 50 + 75
    (Decimal("5"), Decimal("10"), Decimal("145")),   # win: 100 - 5 + 50
])
def test_settle_bet_won_payout_parametrized(
    wallet: Wallet, stake: Decimal, odds: Decimal, expected_balance: Decimal
) -> None:
    bet = wallet.place_bet(stake, odds)
    wallet.settle_bet(bet, won=True)
    assert wallet.balance == expected_balance
