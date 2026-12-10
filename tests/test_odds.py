import pytest
from odds import payout, decimal_to_fractional

@pytest.mark.parametrize("stake, odds, expected", [
    (10, 2.0, 20.0),
    (10, 2.5, 25.0),
    pytest.param(3, 1.1, 3.3, marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason="bug #1: float math in payout()")),
])
def test_payout_parametrized(stake: float, odds: float, expected: float) -> None:
    assert payout(stake, odds) == expected

def test_payout_invalid_odds() -> None:
    with pytest.raises(ValueError, match="greater than 1"):
        payout(10, 1.0)

def test_fractional_awkward_float() -> None:
    assert decimal_to_fractional(2.1) == "11/10"

def test_fractional_between_1_and_2() -> None:
    assert decimal_to_fractional(1.5) == "1/2"

def test_decimal_to_fractional_invalid_odds() -> None:
    with pytest.raises(ValueError, match="greater than 1"):
        decimal_to_fractional(1.0)