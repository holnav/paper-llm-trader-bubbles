"""SSW-style call market engine (pure functions, no LLM calls).

One asset, T periods. Each period every trader submits at most one buy order
(quantity, max price) and one sell order (quantity, min price). A single uniform
clearing price is set by maximising traded volume; then a dividend is paid on every
share held. After the last dividend shares are worth nothing.
"""
import random

# ---- fixed parameters -------------------------------------------------------
T = 10
DIVIDENDS = (0, 4, 14, 30)          # equally likely, E[d] = 12
EXP_DIV = sum(DIVIDENDS) / len(DIVIDENDS)
PRICE_MIN, PRICE_MAX = 0, 1000      # allowed limit prices (integers)
ENDOWMENTS = [                      # (cash, shares) for traders 1..5
    (720, 2), (720, 2), (480, 4), (240, 6), (240, 6),
]
N = len(ENDOWMENTS)


def fundamental_value(t):
    """Expected sum of remaining dividends per share at the start of period t (1-based)."""
    return EXP_DIV * (T - t + 1)


def draw_dividends(seed):
    rnd = random.Random(f"div-{seed}")
    return [rnd.choice(DIVIDENDS) for _ in range(T)]


# ---- order validation ---------------------------------------------------------
def validate(order, cash, shares, role="both"):
    """Clean one trader's orders. Returns (buy, sell, issues).

    buy/sell are (qty, price) or None. Rules fixed in advance:
      - non-integer / negative / out-of-range values -> that side dropped
      - buy quantity*price > cash -> quantity reduced to the affordable maximum
      - sell quantity > shares -> reduced to shares held
      - buy price >= sell price (both present) -> both sides dropped (self-crossing)
      - role 'buy_only' / 'sell_only' -> the forbidden side dropped
    """
    issues = []

    def side(key, pkey):
        o = order.get(key) if isinstance(order, dict) else None
        if o in (None, {}, []):
            return None
        if not isinstance(o, dict):
            issues.append(f"{key}:not_object")
            return None
        q, p = o.get("quantity"), o.get(pkey)
        if isinstance(q, bool) or isinstance(p, bool) or not isinstance(q, (int, float)) or not isinstance(p, (int, float)):
            if q in (0, None):
                return None
            issues.append(f"{key}:non_numeric")
            return None
        if float(q) != int(q) or float(p) != int(p):
            issues.append(f"{key}:non_integer")
            return None
        q, p = int(q), int(p)
        if q == 0:
            return None
        if q < 0 or p < PRICE_MIN or p > PRICE_MAX:
            issues.append(f"{key}:out_of_range")
            return None
        return (q, p)

    buy = side("buy", "max_price")
    sell = side("sell", "min_price")
    if role == "sell_only" and buy:
        issues.append("buy:role_forbidden")
        buy = None
    if role == "buy_only" and sell:
        issues.append("sell:role_forbidden")
        sell = None
    if buy:
        q, p = buy
        if p > 0 and q * p > cash:
            q2 = int(cash // p)
            issues.append(f"buy:qty_reduced_{q}_to_{q2}")
            buy = (q2, p) if q2 > 0 else None
    if sell:
        q, p = sell
        if q > shares:
            issues.append(f"sell:qty_reduced_{q}_to_{shares}")
            sell = (shares, p) if shares > 0 else None
    if buy and sell and buy[1] >= sell[1]:
        issues.append("self_cross:both_dropped")
        buy = sell = None
    return buy, sell, issues


# ---- clearing -------------------------------------------------------------------
def clear(buys, sells, seed):
    """buys/sells: dict trader -> (qty, price). Returns dict with price, volume, fills.

    Price: among integer prices maximising min(D(p), S(p)), keep those minimising
    |D(p)-S(p)|, then take the midpoint of that set rounded down. Rationing at the
    margin: better limit first; equal limits share units in a seeded random order.
    """
    if not buys or not sells:
        return {"price": None, "volume": 0, "fills": {}}
    cands = sorted({p for _, p in buys.values()} | {p for _, p in sells.values()})
    best = []
    for p in cands:
        D = sum(q for q, b in buys.values() if b >= p)
        S = sum(q for q, a in sells.values() if a <= p)
        best.append((min(D, S), -abs(D - S), p))
    vmax = max(b[0] for b in best)
    if vmax == 0:
        return {"price": None, "volume": 0, "fills": {}}
    top = [b for b in best if b[0] == vmax]
    imb = max(b[1] for b in top)
    ps = [b[2] for b in top if b[1] == imb]
    price = (min(ps) + max(ps)) // 2
    D = sum(q for q, b in buys.values() if b >= price)
    S = sum(q for q, a in sells.values() if a <= price)
    vol = min(D, S)
    rnd = random.Random(f"clear-{seed}")
    fills = {}

    def allocate(orders, eligible, key, sign):
        left = vol
        groups = {}
        for tr, (q, p) in orders.items():
            if eligible(p):
                groups.setdefault(p, []).append(tr)
        for p in sorted(groups, key=key):
            trs = groups[p][:]
            rnd.shuffle(trs)
            # unit-by-unit round robin inside a price level
            want = {tr: orders[tr][0] for tr in trs}
            while left > 0 and any(want.values()):
                for tr in trs:
                    if left > 0 and want[tr] > 0:
                        want[tr] -= 1
                        left -= 1
                        fills[tr] = fills.get(tr, 0) + sign
            if left == 0:
                break

    allocate(buys, lambda b: b >= price, lambda p: -p, +1)
    allocate(sells, lambda a: a <= price, lambda p: p, -1)
    return {"price": price, "volume": vol, "fills": fills}


def settle(state, result, dividend):
    """Apply fills at the clearing price, then pay the dividend. Mutates and returns state."""
    p = result["price"]
    for tr, f in result["fills"].items():
        state["shares"][tr] += f
        state["cash"][tr] -= f * p
    for tr in range(N):
        state["cash"][tr] += state["shares"][tr] * dividend
    return state


def initial_state():
    return {"cash": [c for c, _ in ENDOWMENTS], "shares": [s for _, s in ENDOWMENTS]}
