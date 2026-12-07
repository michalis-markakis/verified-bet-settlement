from decimal import Decimal
from models import Bet, BetState


class Wallet:
    def __init__(self, balance: Decimal = Decimal("0")) -> None:
        self.balance = balance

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
        return Bet(stake=stake, odds=odds, state=BetState.OPEN)

    def settle_bet(self, bet: Bet, won: bool) -> Bet:
        if bet.state != BetState.OPEN:
            raise ValueError("bet is not already settled")
        if won:
            self.balance += bet.stake * bet.odds
            return Bet(stake=bet.stake, odds=bet.odds, state=BetState.WON)
        return Bet(stake=bet.stake, odds=bet.odds, state=BetState.LOST)
