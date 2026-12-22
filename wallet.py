from dataclasses import replace
from decimal import Decimal, InvalidOperation
from uuid import UUID
from models import Bet, BetState
from odds import payout

CENT = Decimal("0.01")


def _check_two_places(value: Decimal, name: str) -> None:
    """Finite and at most 2 decimal places; raises ValueError otherwise."""
    if not value.is_finite():
        raise ValueError(f"{name} must be a finite number")
    try:
        rounded = value.quantize(CENT)
    except InvalidOperation:  # too many digits to represent in cents
        raise ValueError(f"{name} is too large") from None
    if value != rounded:
        raise ValueError(f"{name} must have at most 2 decimal places")


def _check_money(amount: Decimal, name: str, allow_zero: bool = False) -> None:
    _check_two_places(amount, name)
    if amount < 0 or (amount == 0 and not allow_zero):
        raise ValueError(f"{name} must be {'non-negative' if allow_zero else 'positive'}")


class Wallet:
    def __init__(self, balance: Decimal = Decimal("0")) -> None:
        _check_money(balance, "opening balance", allow_zero=True)
        self.balance = balance
        self._open_bets: dict[UUID, Bet] = {}

    def deposit(self, amount: Decimal) -> None:
        _check_money(amount, "deposit amount")
        self.balance += amount

    def withdraw(self, amount: Decimal) -> None:
        _check_money(amount, "withdrawal amount")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount

    def place_bet(self, stake: Decimal, odds: Decimal) -> Bet:
        _check_money(stake, "stake")
        _check_two_places(odds, "odds")
        if odds <= Decimal("1"):
            raise ValueError("odds must be greater than 1.0")
        if stake > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= stake
        bet = Bet(stake=stake, odds=odds, state=BetState.OPEN)
        self._open_bets[bet.bet_id] = bet
        return bet

    def settle_bet(self, bet: Bet, won: bool) -> Bet:
        placed = self._open_bets.pop(bet.bet_id, None)
        if placed is None:
            raise ValueError("unknown or already settled bet")
        if won:
            self.balance += payout(placed.stake, placed.odds)
            return replace(placed, state=BetState.WON)
        return replace(placed, state=BetState.LOST)

    def void_bet(self, bet: Bet) -> Bet:
        """Refund the stake of an open bet and mark it VOID."""
        placed = self._open_bets.pop(bet.bet_id, None)
        if placed is None:
            raise ValueError("unknown or already settled bet")
        self.balance += placed.stake
        return replace(placed, state=BetState.VOID)
