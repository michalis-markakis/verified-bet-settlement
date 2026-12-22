from decimal import Decimal as D

import pytest

from odds import decimal_to_fractional


@pytest.mark.parametrize(
    "odds, expected",
    [("1.1", "1/10"), ("1.10", "1/10"), ("2.50", "3/2"), ("2", "1/1"), ("1.01", "1/100"), ("1.33", "33/100"), ("1000.99", "99999/100")],
)
def test_exact_fractions(odds, expected):
    assert decimal_to_fractional(D(odds)) == expected


@pytest.mark.parametrize("bad", ["1", "0.5", "0", "-2", "NaN", "Infinity", "-Infinity", "1.333", "2.001"])
def test_invalid_odds_raise_value_error(bad):
    with pytest.raises(ValueError):
        decimal_to_fractional(D(bad))
