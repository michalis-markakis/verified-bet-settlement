from dataclasses import replace
from decimal import Decimal
from uuid import UUID
from models import Bet, BetState


class Wallet:
    def __init__(self, balance: Decimal = Decimal("0")) -> None:
        self.balance = balance
        self._open_bets: dict[UUID, Bet] = {}

    def deposit(self, amount: Decimal) -> None:
        if amount <= Decimal("0"):
            raise ValueError("deposit amount must be positive")
        self.balance += amount

    def withdraw(self, amount: Decimal) -> None:
        if amount <= Decimal("0"):
            raise ValueError("withdrawal amount must be positive")
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount

    def place_bet(self, stake: Decimal, odds: Decimal) -> Bet:
        if stake <= Decimal("0"):
            raise ValueError("stake must be positive")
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
            self.balance += placed.stake * placed.odds
            return replace(placed, state=BetState.WON)
        return replace(placed, state=BetState.LOST)
