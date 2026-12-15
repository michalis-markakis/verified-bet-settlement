import pytest
from decimal import Decimal
from odds import payout, decimal_to_fractional

@pytest.mark.parametrize("stake, odds, expected", [
    (Decimal("10"), Decimal("2.0"), Decimal("20.00")),
    (Decimal("10"), Decimal("2.5"), Decimal("25.00")),
    (Decimal("3"), Decimal("1.1"), Decimal("3.30")),      # was bug #1 with floats
    (Decimal("3.33"), Decimal("1.33"), Decimal("4.42")),  # 4.4289 rounded down
])
def test_payout_parametrized(stake: Decimal, odds: Decimal, expected: Decimal) -> None:
    assert payout(stake, odds) == expected

def test_payout_invalid_odds() -> None:
    with pytest.raises(ValueError, match="greater than 1"):
        payout(Decimal("10"), Decimal("1.0"))

def test_fractional_awkward_float() -> None:
    assert decimal_to_fractional(2.1) == "11/10"

def test_fractional_between_1_and_2() -> None:
    assert decimal_to_fractional(1.5) == "1/2"

def test_decimal_to_fractional_invalid_odds() -> None:
    with pytest.raises(ValueError, match="greater than 1"):
        decimal_to_fractional(1.0)
