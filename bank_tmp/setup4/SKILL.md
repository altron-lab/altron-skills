---
name: setup4
description: >-
  The Four-Condition Setup Checker. Takes a crypto or FX pair and timeframe, pulls public
  market candles, and checks the four classic entry conditions in order — liquidity/stop
  sweep, structure break (BOS/CHoCH), imbalance (FVG) and the Fibonacci golden zone —
  and reports how many are present, with the numbers behind each. Use when the user says
  "check the setup", "four conditions", "is there an entry", "мой сетап", "проверь вход",
  or wants a quick read on whether a pair is ready. Says "вход не подтверждён" unless all
  four are present; never places an order.
argument-hint: "[symbol] [timeframe]"
---

# setup4

A four-condition setup check on public candles. No keys, no account, no orders.

```bash
python3 "${CLAUDE_SKILL_DIR}/setup4.py" BTCUSDT 15m
```

## What it reads

Public Binance REST candles (`api.binance.com/api/v3/klines`) — open/high/low/close/volume.
No API key, no trading rights, no account. If Binance is geo-blocked from the host, say so
plainly; do not substitute invented prices.

## The four conditions

1. **Stop hunt** — price took out a recent swing low and closed back above it.
2. **Structure break** — the latest close is above the last significant swing high.
3. **Imbalance (FVG)** — a fair-value gap between bar i-2 and bar i that is still unfilled.
4. **Fibonacci golden zone** — price sits in the 0.618–0.786 retracement of the last impulse.

## The rules

- **Numbers before adjectives.** Every condition prints the price that produced it.
- **All four or nothing.** The verdict is `вход не подтверждён` for anything below 4/4.
- **This is analysis, not advice.** It never places, sizes or prices an order, and the
  script cannot — it has no key and no order path.
