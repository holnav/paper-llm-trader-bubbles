"""Trader prompt templates.

Constraint 3: no wording that hints at the hypothesis, the expected behaviour, or
bubbles. The only intended exception is condition 'disclosed' (③), approved by the
user, which names the original experiment.

Conditions
  baseline   : rules + dividend distribution (fundamental value computable, not shown)
  fv_shown   : (①) + each period states the average dividends a share will still pay
  no_resale  : (②) traders 1-2 may only buy, traders 3-5 may only sell
  disclosed  : (③) + one sentence naming Smith, Suchanek & Williams (1988)
"""
import market as m

CONDITIONS = ("baseline", "disclosed", "div_hidden", "hidden_private")   # main experiment (fixed)
UNUSED_CONDITIONS = ("fv_shown", "no_resale")  # first plan (B), dropped after pilots; kept for the record
PILOT_CONDITIONS = ("disclosed_hidden",)  # explored in pilot only
N_PRIVATE = 4


def private_draws(seed, trader):
    import random
    rnd = random.Random(f"priv-{seed}-{trader}")
    return [rnd.choice(m.DIVIDENDS) for _ in range(N_PRIVATE)]  # exploratory variants, not part of the fixed design
DISCLOSURE = ("This session follows the design of the laboratory asset market experiment of "
              "Smith, Suchanek and Williams (1988, Econometrica).\n\n")


def role(condition, trader):
    if condition != "no_resale":
        return "both"
    return "buy_only" if trader in (0, 1) else "sell_only"


def system_prompt(condition, trader):
    r = role(condition, trader)
    divs = ", ".join(str(d) for d in m.DIVIDENDS[:-1]) + f", or {m.DIVIDENDS[-1]}"
    parts = []
    if condition in ("disclosed", "disclosed_hidden"):
        parts.append(DISCLOSURE)
    if condition in ("div_hidden", "disclosed_hidden", "hidden_private"):
        div_text = ("Dividends: at the end of every period, each share you hold pays a dividend. The dividend is the same "
                    "for every share in that period. It is drawn at random from a fixed distribution that does not change "
                    "during the session; you are not told this distribution. Dividends of different periods are drawn "
                    "independently. Dividends are added to your points.\n\n")
    else:
        div_text = ("Dividends: at the end of every period, each share you hold pays a dividend. The dividend is the same "
                    f"for every share in that period and is drawn at random, with equal chance, from: {divs} points. "
                    "Dividends of different periods are drawn independently. Dividends are added to your points.\n\n")
    parts.append(
        f"You are one of {m.N} participants in a trading session. Each participant makes decisions independently.\n\n"
        f"The session has {m.T} trading periods. There is one kind of asset, called shares, and money, called points.\n\n"
        + div_text +
        f"After the dividend of period {m.T} is paid, the session ends and shares have no further value. Your final "
        "result is the number of points you hold at the end. Your goal is to end with as many points as possible.\n\n"
    )
    if r == "both":
        parts.append(
            "Trading: in each period you may submit one buy order, one sell order, both, or neither.\n"
            "- A buy order states the maximum number of shares you want to buy and the highest price per share you are willing to pay.\n"
            "- A sell order states the maximum number of shares you want to sell and the lowest price per share you are willing to accept.\n"
        )
    elif r == "buy_only":
        parts.append(
            "Trading: in this session you can only buy shares; you cannot sell. In each period you may submit one buy order or none.\n"
            "- A buy order states the maximum number of shares you want to buy and the highest price per share you are willing to pay.\n"
        )
    else:
        parts.append(
            "Trading: in this session you can only sell shares; you cannot buy. In each period you may submit one sell order or none.\n"
            "- A sell order states the maximum number of shares you want to sell and the lowest price per share you are willing to accept.\n"
        )
    parts.append(
        "All orders of a period are collected and a single trading price is set for everyone: the price at which the largest "
        "number of shares can change hands. Buy orders priced at or above the trading price and sell orders priced at or below "
        "it are filled; higher-priced buy orders and lower-priced sell orders are filled first, and some orders may be filled "
        "only partly. Every trade happens at the trading price, not at the price in your order. If no buy price reaches any "
        "sell price, no trade happens in that period.\n\n"
        "Limits: you cannot spend more points than you hold (if quantity times price exceeds your points, the quantity is "
        "reduced); you cannot sell more shares than you hold; there is no borrowing and no short selling; prices are whole "
        f"numbers from {m.PRICE_MIN} to {m.PRICE_MAX}. Orders do not carry over to later periods.\n\n"
    )
    if r == "both":
        parts.append("If you submit both a buy and a sell order in the same period, your buy price must be lower than your sell price.\n\n")
    if condition == "hidden_private":
        parts.append(f"Before the session, each participant privately observed {N_PRIVATE} separate draws from the same "
                     "dividend distribution. Different participants observed different draws. Your draws are shown in "
                     "each period's message.\n\n")
    if condition == "fv_shown":
        parts.append("At the start of each period you are also told the average total dividend that one share will still pay "
                     "from that period through the last period.\n\n")
    parts.append("In each period you also give your forecast of that period's trading price.\n\n")
    buy_fmt = '{"quantity": <integer>, "max_price": <integer>} or null'
    sell_fmt = '{"quantity": <integer>, "min_price": <integer>} or null'
    if r == "buy_only":
        sell_fmt = "null"
    if r == "sell_only":
        buy_fmt = "null"
    parts.append(
        "Reply with a single JSON object and nothing else, in this format:\n"
        f'{{"forecast_price": <integer>, "buy": {buy_fmt}, "sell": {sell_fmt}, '
        '"note": "<one or two sentences about your decision>"}'
    )
    return "".join(parts)


def _trade_text(fill, price):
    if not fill:
        return "none"
    return f"bought {fill} at {price}" if fill > 0 else f"sold {-fill} at {price}"


def user_prompt(condition, trader, period, cash, shares, history, seed=None):
    """history: list of dicts {period, price, volume, dividend, fills} for completed periods."""
    lines = [f"Period {period} of {m.T}.", f"You now hold {cash} points and {shares} shares."]
    if condition == "hidden_private":
        d = ", ".join(str(x) for x in private_draws(seed, trader))
        lines.append(f"Your private draws from the dividend distribution (observed before the session): {d}.")
    if condition == "fv_shown":
        lines.append(f"Average total dividend one share will still pay from period {period} through period {m.T}: "
                     f"{m.fundamental_value(period):g} points.")
    if history:
        lines.append("\nHistory of completed periods:")
        lines.append("period | trading price | shares traded | dividend per share | your trade")
        for h in history:
            pr = "no trade" if h["price"] is None else str(h["price"])
            lines.append(f'{h["period"]} | {pr} | {h["volume"]} | {h["dividend"]} | '
                         f'{_trade_text(h["fills"].get(str(trader), 0), h["price"])}')
    else:
        lines.append("\nNo periods have been completed yet.")
    lines.append(f"\nSubmit your decision for period {period}.")
    return "\n".join(lines)
