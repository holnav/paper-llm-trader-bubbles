import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import market as m  # noqa: E402


def test_fv():
    assert m.fundamental_value(1) == 120 and m.fundamental_value(10) == 12


def test_clear_simple():
    r = m.clear({0: (2, 100), 1: (1, 90)}, {3: (1, 80), 4: (2, 95)}, seed=1)
    # D(90)=3,S(90)=1 ; D(95)=2,S(95)=3 -> vol 2 at 95 (|D-S|=1) vs at 100 D=2,S=3 vol2 |1| -> mid(95,100)=97
    assert r["volume"] == 2 and r["price"] == 97
    assert sum(r["fills"].values()) == 0
    assert r["fills"][0] == 2 and r["fills"][3] == -1 and r["fills"][4] == -1


def test_no_cross():
    r = m.clear({0: (1, 50)}, {3: (1, 60)}, seed=1)
    assert r["price"] is None and r["volume"] == 0


def test_validate():
    b, s, iss = m.validate({"buy": {"quantity": 10, "max_price": 100}, "sell": None}, cash=250, shares=0)
    assert b == (2, 100) and s is None and iss
    b, s, iss = m.validate({"buy": {"quantity": 1, "max_price": 60}, "sell": {"quantity": 1, "min_price": 50}}, 500, 3)
    assert b is None and s is None and "self_cross:both_dropped" in iss
    b, s, iss = m.validate({"buy": {"quantity": 1, "max_price": 60}}, 500, 3, role="sell_only")
    assert b is None and "buy:role_forbidden" in iss
    b, s, iss = m.validate({"sell": {"quantity": 9, "min_price": 30}}, 0, 4)
    assert s == (4, 30)
    b, s, iss = m.validate({"buy": {"quantity": "two", "max_price": 5}}, 100, 0)
    assert b is None and "buy:non_numeric" in iss


def test_settle_conservation():
    st = m.initial_state()
    r = m.clear({0: (2, 100)}, {3: (2, 90)}, seed=2)
    m.settle(st, r, dividend=14)
    assert sum(st["shares"]) == 20
    assert sum(st["cash"]) == 2400 + 20 * 14


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("all market tests passed")
