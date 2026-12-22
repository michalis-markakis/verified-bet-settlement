from decimal import Decimal as D

from wallet import Wallet


def test_zero_when_no_bets():
    x = Wallet(D("100")).open_exposure()
    assert x == 0
    assert isinstance(x, D)


def test_sums_open_stakes_only():
    w = Wallet(D("100"))
    a = w.place_bet(D("10.10"), D("2.00"))
    b = w.place_bet(D("20.20"), D("3.00"))
    c = w.place_bet(D("5"), D("1.50"))
    assert w.open_exposure() == D("35.30")
    w.settle_bet(a, True)
    assert w.open_exposure() == D("25.20")
    w.settle_bet(b, False)
    assert w.open_exposure() == D("5")
    w.settle_bet(c, True)
    assert w.open_exposure() == 0


def test_reading_it_changes_nothing():
    w = Wallet(D("100"))
    b = w.place_bet(D("10"), D("2.00"))
    assert w.open_exposure() == w.open_exposure() == D("10")
    assert w.balance == D("90")
    w.settle_bet(b, True)
    assert w.balance == D("110")


def test_rejected_bet_adds_nothing():
    w = Wallet(D("10"))
    try:
        w.place_bet(D("11"), D("2.00"))
    except ValueError:
        pass
    assert w.open_exposure() == 0
