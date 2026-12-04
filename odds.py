from fractions import Fraction

def decimal_to_fractional(decimal_odds: float) -> str:
    if decimal_odds <= 1.0:
        raise ValueError("decimal_odds must be greater than 1.0")
    fraction = Fraction(decimal_odds - 1).limit_denominator()
    return f"{fraction.numerator}/{fraction.denominator}"

def payout(stake: float, decimal_odds: float) -> float:
    if decimal_odds <= 1.0:
        raise ValueError("decimal_odds must be greater than 1.0")
    return stake * decimal_odds