from fractions import Fraction

def decimal_to_fractional(decimal_odds: float) -> str:
    """2.5 -> '3/2', 3.0 -> '2/1', 1.5 -> '1/2'"""
    fraction = Fraction(decimal_odds - 1).limit_denominator()
    return f"{fraction.numerator}/{fraction.denominator}"

def payout(stake: float, decimal_odds: float) -> float:
    """Total return including stake: 10 at 2.5 -> 25.0"""
    return stake * decimal_odds