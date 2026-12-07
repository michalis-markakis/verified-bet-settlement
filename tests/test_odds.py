import pytest
from odds import payout, decimal_to_fractional

@pytest.mark.parametrize("stake, odds, expected", [(10, 2.0, 20.0), (10, 2.5, 25.0), (3, 1.1, 3.3)])
def test_payout_parametrized(stake: float, odds: float, expected: float) -> None:
    assert payout(stake, odds) == pytest.approx(expected)

def test_payout_invalid_odds() -> None:
    with pytest.raises(ValueError):
        payout(10, 1.0)

def test_fractional_awkward_float() -> None:
    assert decimal_to_fractional(2.1) == "11/10"

def test_decimal_to_fractional_invalid_odds() -> None:
    with pytest.raises(ValueError):
        decimal_to_fractional(1.0)