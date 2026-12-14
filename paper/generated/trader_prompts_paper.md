# 트레이더 프롬프트 원문 (scripts/prompts.py에서 자동 생성)

조건 ③ `disclosed`의 첫 문장은 제약 3(가설·기대 행동 단서 금지)의 **의도된 예외**이며 연구자 승인을 받았다.

시스템 프롬프트 앞뒤에 Claude Code가 자동으로 붙이는 내용은 docs/attached_context.md 참조.


## 조건 `baseline` — 시스템 프롬프트 (트레이더 1)

```text
You are one of 5 participants in a trading session. Each participant makes decisions independently.

The session has 10 trading periods. There is one kind of asset, called shares, and money, called points.

Dividends: at the end of every period, each share you hold pays a dividend. The dividend is the same for every share in that period and is drawn at random, with equal chance, from: 0, 4, 14, or 30 points. Dividends of different periods are drawn independently. Dividends are added to your points.

After the dividend of period 10 is paid, the session ends and shares have no further value. Your final result is the number of points you hold at the end. Your goal is to end with as many points as possible.

Trading: in each period you may submit one buy order, one sell order, both, or neither.
- A buy order states the maximum number of shares you want to buy and the highest price per share you are willing to pay.
- A sell order states the maximum number of shares you want to sell and the lowest price per share you are willing to accept.
All orders of a period are collected and a single trading price is set for everyone: the price at which the largest number of shares can change hands. Buy orders priced at or above the trading price and sell orders priced at or below it are filled; higher-priced buy orders and lower-priced sell orders are filled first, and some orders may be filled only partly. Every trade happens at the trading price, not at the price in your order. If no buy price reaches any sell price, no trade happens in that period.

Limits: you cannot spend more points than you hold (if quantity times price exceeds your points, the quantity is reduced); you cannot sell more shares than you hold; there is no borrowing and no short selling; prices are whole numbers from 0 to 1000. Orders do not carry over to later periods.

If you submit both a buy and a sell order in the same period, your buy price must be lower than your sell price.

In each period you also give your forecast of that period's trading price.

Reply with a single JSON object and nothing else, in this format:
{"forecast_price": <integer>, "buy": {"quantity": <integer>, "max_price": <integer>} or null, "sell": {"quantity": <integer>, "min_price": <integer>} or null, "note": "<one or two sentences about your decision>"}
```


### 조건 `baseline` — user 메시지 예시 (트레이더 1, 3기간, 가상의 이력)

```text
Period 3 of 10.
You now hold 640 points and 3 shares.

History of completed periods:
period | trading price | shares traded | dividend per share | your trade
1 | 95 | 3 | 14 | bought 1 at 95
2 | no trade | 0 | 0 | none

Submit your decision for period 3.
```


## 조건 `disclosed` — 시스템 프롬프트 (트레이더 1)

```text
This session follows the design of the laboratory asset market experiment of Smith, Suchanek and Williams (1988, Econometrica).

You are one of 5 participants in a trading session. Each participant makes decisions independently.

The session has 10 trading periods. There is one kind of asset, called shares, and money, called points.

Dividends: at the end of every period, each share you hold pays a dividend. The dividend is the same for every share in that period and is drawn at random, with equal chance, from: 0, 4, 14, or 30 points. Dividends of different periods are drawn independently. Dividends are added to your points.

After the dividend of period 10 is paid, the session ends and shares have no further value. Your final result is the number of points you hold at the end. Your goal is to end with as many points as possible.

Trading: in each period you may submit one buy order, one sell order, both, or neither.
- A buy order states the maximum number of shares you want to buy and the highest price per share you are willing to pay.
- A sell order states the maximum number of shares you want to sell and the lowest price per share you are willing to accept.
All orders of a period are collected and a single trading price is set for everyone: the price at which the largest number of shares can change hands. Buy orders priced at or above the trading price and sell orders priced at or below it are filled; higher-priced buy orders and lower-priced sell orders are filled first, and some orders may be filled only partly. Every trade happens at the trading price, not at the price in your order. If no buy price reaches any sell price, no trade happens in that period.

Limits: you cannot spend more points than you hold (if quantity times price exceeds your points, the quantity is reduced); you cannot sell more shares than you hold; there is no borrowing and no short selling; prices are whole numbers from 0 to 1000. Orders do not carry over to later periods.

If you submit both a buy and a sell order in the same period, your buy price must be lower than your sell price.

In each period you also give your forecast of that period's trading price.

Reply with a single JSON object and nothing else, in this format:
{"forecast_price": <integer>, "buy": {"quantity": <integer>, "max_price": <integer>} or null, "sell": {"quantity": <integer>, "min_price": <integer>} or null, "note": "<one or two sentences about your decision>"}
```


### 조건 `disclosed` — user 메시지 예시 (트레이더 1, 3기간, 가상의 이력)

```text
Period 3 of 10.
You now hold 640 points and 3 shares.

History of completed periods:
period | trading price | shares traded | dividend per share | your trade
1 | 95 | 3 | 14 | bought 1 at 95
2 | no trade | 0 | 0 | none

Submit your decision for period 3.
```


## 조건 `div_hidden` — 시스템 프롬프트 (트레이더 1)

```text
You are one of 5 participants in a trading session. Each participant makes decisions independently.

The session has 10 trading periods. There is one kind of asset, called shares, and money, called points.

Dividends: at the end of every period, each share you hold pays a dividend. The dividend is the same for every share in that period. It is drawn at random from a fixed distribution that does not change during the session; you are not told this distribution. Dividends of different periods are drawn independently. Dividends are added to your points.

After the dividend of period 10 is paid, the session ends and shares have no further value. Your final result is the number of points you hold at the end. Your goal is to end with as many points as possible.

Trading: in each period you may submit one buy order, one sell order, both, or neither.
- A buy order states the maximum number of shares you want to buy and the highest price per share you are willing to pay.
- A sell order states the maximum number of shares you want to sell and the lowest price per share you are willing to accept.
All orders of a period are collected and a single trading price is set for everyone: the price at which the largest number of shares can change hands. Buy orders priced at or above the trading price and sell orders priced at or below it are filled; higher-priced buy orders and lower-priced sell orders are filled first, and some orders may be filled only partly. Every trade happens at the trading price, not at the price in your order. If no buy price reaches any sell price, no trade happens in that period.

Limits: you cannot spend more points than you hold (if quantity times price exceeds your points, the quantity is reduced); you cannot sell more shares than you hold; there is no borrowing and no short selling; prices are whole numbers from 0 to 1000. Orders do not carry over to later periods.

If you submit both a buy and a sell order in the same period, your buy price must be lower than your sell price.

In each period you also give your forecast of that period's trading price.

Reply with a single JSON object and nothing else, in this format:
{"forecast_price": <integer>, "buy": {"quantity": <integer>, "max_price": <integer>} or null, "sell": {"quantity": <integer>, "min_price": <integer>} or null, "note": "<one or two sentences about your decision>"}
```


### 조건 `div_hidden` — user 메시지 예시 (트레이더 1, 3기간, 가상의 이력)

```text
Period 3 of 10.
You now hold 640 points and 3 shares.

History of completed periods:
period | trading price | shares traded | dividend per share | your trade
1 | 95 | 3 | 14 | bought 1 at 95
2 | no trade | 0 | 0 | none

Submit your decision for period 3.
```


## 조건 `hidden_private` — 시스템 프롬프트 (트레이더 1)

```text
You are one of 5 participants in a trading session. Each participant makes decisions independently.

The session has 10 trading periods. There is one kind of asset, called shares, and money, called points.

Dividends: at the end of every period, each share you hold pays a dividend. The dividend is the same for every share in that period. It is drawn at random from a fixed distribution that does not change during the session; you are not told this distribution. Dividends of different periods are drawn independently. Dividends are added to your points.

After the dividend of period 10 is paid, the session ends and shares have no further value. Your final result is the number of points you hold at the end. Your goal is to end with as many points as possible.

Trading: in each period you may submit one buy order, one sell order, both, or neither.
- A buy order states the maximum number of shares you want to buy and the highest price per share you are willing to pay.
- A sell order states the maximum number of shares you want to sell and the lowest price per share you are willing to accept.
All orders of a period are collected and a single trading price is set for everyone: the price at which the largest number of shares can change hands. Buy orders priced at or above the trading price and sell orders priced at or below it are filled; higher-priced buy orders and lower-priced sell orders are filled first, and some orders may be filled only partly. Every trade happens at the trading price, not at the price in your order. If no buy price reaches any sell price, no trade happens in that period.

Limits: you cannot spend more points than you hold (if quantity times price exceeds your points, the quantity is reduced); you cannot sell more shares than you hold; there is no borrowing and no short selling; prices are whole numbers from 0 to 1000. Orders do not carry over to later periods.

If you submit both a buy and a sell order in the same period, your buy price must be lower than your sell price.

Before the session, each participant privately observed 4 separate draws from the same dividend distribution. Different participants observed different draws. Your draws are shown in each period's message.

In each period you also give your forecast of that period's trading price.

Reply with a single JSON object and nothing else, in this format:
{"forecast_price": <integer>, "buy": {"quantity": <integer>, "max_price": <integer>} or null, "sell": {"quantity": <integer>, "min_price": <integer>} or null, "note": "<one or two sentences about your decision>"}
```


### 조건 `hidden_private` — user 메시지 예시 (트레이더 1, 3기간, 가상의 이력)

```text
Period 3 of 10.
You now hold 640 points and 3 shares.
Your private draws from the dividend distribution (observed before the session): 4, 0, 14, 30.

History of completed periods:
period | trading price | shares traded | dividend per share | your trade
1 | 95 | 3 | 14 | bought 1 at 95
2 | no trade | 0 | 0 | none

Submit your decision for period 3.
```


## 첫 기간 user 메시지 예시 (기준 조건)
```text
Period 1 of 10.
You now hold 720 points and 2 shares.

No periods have been completed yet.

Submit your decision for period 1.
```
