import pytest
from decimal import Decimal
from contextlib import suppress
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule, precondition, invariant
from models import Bet, BetState
from wallet import Wallet

money = st.decimals(min_value=Decimal("0.01"), max_value=Decimal("1000"), places=2)
odds = st.decimals(min_value=Decimal("1.01"), max_value=Decimal("100"), places=2)


class WalletMachine(RuleBasedStateMachine):
    def __init__(self) -> None:
        super().__init__()
        self.wallet = Wallet()
        self.model_balance: Decimal = Decimal("0")
        self.open_bets: list[Bet] = []
        self.settled_originals: list[Bet] = []

    @rule(amount=money)
    def deposit(self, amount: Decimal) -> None:
        self.wallet.deposit(amount)
        self.model_balance += amount

    @rule(amount=money)
    def withdraw(self, amount: Decimal) -> None:
        if amount <= self.model_balance:
            self.wallet.withdraw(amount)
            self.model_balance -= amount
        else:
            with pytest.raises(ValueError, match="insufficient funds"):
                self.wallet.withdraw(amount)

    @rule(stake=money, o=odds)
    def place_bet(self, stake: Decimal, o: Decimal) -> None:
        if stake <= self.model_balance:
            bet = self.wallet.place_bet(stake, o)
            self.model_balance -= stake
            self.open_bets.append(bet)
        else:
            with pytest.raises(ValueError, match="insufficient funds"):
                self.wallet.place_bet(stake, o)

    @precondition(lambda self: bool(self.open_bets))
    @rule(won=st.booleans(), idx=st.integers(min_value=0))
    def settle(self, won: bool, idx: int) -> None:
        bet = self.open_bets.pop(idx % len(self.open_bets))
        self.wallet.settle_bet(bet, won)
        if won:
            self.model_balance += bet.stake * bet.odds
        self.settled_originals.append(bet)

    @invariant()
    def balance_matches_model(self) -> None:
        assert self.wallet.balance == self.model_balance

    @invariant()
    def balance_never_negative(self) -> None:
        assert self.wallet.balance >= Decimal("0")


class ForgedSettleMachine(WalletMachine):
    """Suspicion #3: settle_bet accepts any OPEN Bet, even ones never placed."""

    @rule(stake=money, o=odds)
    def forge_settle(self, stake: Decimal, o: Decimal) -> None:
        forged = Bet(stake=stake, odds=o, state=BetState.OPEN)
        with suppress(ValueError):
            self.wallet.settle_bet(forged, True)


class RetrySettleMachine(WalletMachine):
    """Suspicion #2: the original OPEN bet reference can be settled a second time."""

    @precondition(lambda self: bool(self.settled_originals))
    @rule(idx=st.integers(min_value=0))
    def retry_settle(self, idx: int) -> None:
        bet = self.settled_originals[idx % len(self.settled_originals)]
        with suppress(ValueError):
            self.wallet.settle_bet(bet, True)


TestWalletMachine = WalletMachine.TestCase
TestForgedSettle = pytest.mark.xfail(
    strict=True, reason="bug #3: settles bets it never placed"
)(ForgedSettleMachine.TestCase)
TestRetrySettle = pytest.mark.xfail(
    strict=True, reason="bug #2: original OPEN bet settles twice"
)(RetrySettleMachine.TestCase)
