from decimal import ROUND_DOWN, Decimal
from fractions import Fraction

CENT = Decimal("0.01")

def decimal_to_fractional(decimal_odds: float) -> str:
    if decimal_odds <= 1.0:
        raise ValueError("decimal_odds must be greater than 1.0")
    fraction = Fraction(decimal_odds - 1).limit_denominator()
    return f"{fraction.numerator}/{fraction.denominator}"

def payout(stake: Decimal, decimal_odds: Decimal) -> Decimal:
    """Winnings for a won bet: stake * odds in exact Decimal math, rounded down to whole cents."""
    if decimal_odds <= 1:
        raise ValueError("decimal_odds must be greater than 1.0")
    return (stake * decimal_odds).quantize(CENT, rounding=ROUND_DOWN)
