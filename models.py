from enum import Enum
from dataclasses import dataclass, field
from decimal import Decimal
from uuid import UUID, uuid4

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
    bet_id: UUID = field(default_factory=uuid4)
