from odds import *

def test_payout_even_money():
    assert payout(10, 2.0) == 20.0

def test_payout_favorable_odds():
    assert payout(10, 3.0) == 30.0

def test_payout_unfavorable_odds():
    assert payout(10, 1.5) == 15.0

def test_fractional_awkward_float():
    assert decimal_to_fractional(2.1) == "11/10"