from enum import Enum
from dataclasses import dataclass
from decimal import Decimal

class BetState(Enum):
    OPEN = "open"
    WON = "won"
    LOST = "lost"
    VOID = "void"

@dataclass(frozen=True)
class Bet:
    stake: Decimal
    odds: Decimal
    state: BetState