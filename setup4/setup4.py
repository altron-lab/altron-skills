#!/usr/bin/env python3
"""setup4 — локальный «Setup AI» без подписки: 4 условия входа по SMC-логике.

Условия (как в референсном приложении):
  1. Сбор стопов (stop hunt / liquidity sweep): цена выбила локальный минимум и вернулась выше.
  2. Слом структуры (BOS/CHoCH): закрытие свечи за последним значимым максимумом (для лонга).
  3. Имбаланс (FVG): гэп между свечами i-2 и i (не перекрытый диапазон).
  4. Золотая зона Фибоначчи: цена в коррекции 0.618–0.786 от импульса.

Данные: публичный Binance REST (api.binance.com/api/v3/klines). Без ключей и без прав.
Использование: python3 setup4.py BTCUSDT 15m
"""
import json, sys, urllib.request, datetime

BIN = "https://api.binance.com/api/v3/klines"


def klines(symbol="BTCUSDT", interval="15m", limit=400):
    url = f"{BIN}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "setup4/1.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        k = json.load(r)
    o = [float(x[1]) for x in k]; h = [float(x[2]) for x in k]
    lo = [float(x[3]) for x in k]; c = [float(x[4]) for x in k]
    v = [float(x[5]) for x in k]
    t = [int(x[0]) for x in k]
    return t, o, h, lo, c, v


def swings(a, n=2):
    lows = [i for i in range(n, len(a) - n) if a[i] == min(a[i - n:i + n + 1])]
    highs = [i for i in range(n, len(a) - n) if a[i] == max(a[i - n:i + n + 1])]
    return lows, highs


def fib_zone(imp_lo, imp_hi, price):
    """0.618–0.786 — зона возврата по Фибоначчи (золотой зона) от импульса."""
    rng = imp_hi - imp_lo
    if rng <= 0:
        return None
    a = imp_hi - rng * 0.618
    b = imp_hi - rng * 0.786
    return (min(a, b), max(a, b))


def analyze(symbol="BTCUSDT", interval="15m", limit=400):
    t, o, h, lo, c, v = klines(symbol, interval, limit)
    lows, highs = swings(lo)[0], swings(h)[0]
    res = {"symbol": symbol, "interval": interval,
           "time": datetime.datetime.fromtimestamp(t[-1] / 1000, datetime.UTC).isoformat(),
           "price": c[-1], "conditions": {}, "notes": []}

    # 1. Сбор стопов: последние бары пробили локальный минимум, но закрылись выше него
    cond1 = False
    last_sl = lows[-1] if lows else None
    for i in range(len(c) - 6, len(c)):
        if last_sl is not None and last_sl < i:
            if lo[i] < lo[last_sl] and c[i] > lo[last_sl]:
                cond1 = True
                res["notes"].append(f"выбит минимум {lo[last_sl]} баром {i}, закрытие выше")
                break
    res["conditions"]["stop_hunt"] = cond1

    # 2. Слом структуры вверх: закрытие выше последнего значимого максимума
    cond2 = False
    last_sh = highs[-1] if highs else None
    if last_sh is not None and last_sh < len(c) - 1:
        cond2 = c[-1] > h[last_sh]
        if cond2:
            res["notes"].append(f"закрытие {c[-1]} выше максимума {h[last_sh]}")
    res["conditions"]["bos"] = cond2

    # 3. Имбаланс FVG: между баром i-2 и i есть незакрытый диапазон
    cond3 = False
    for i in range(len(c) - 20, len(c)):
        if h[i - 2] < lo[i]:
            cond3 = True
            res["notes"].append(f"FVG {h[i-2]}..{lo[i]} (бар {i})")
            res["fvg"] = (h[i - 2], lo[i])
            break
    res["conditions"]["fvg"] = cond3

    # 4. Золотая зона Фибоначчи по последнему импульсу
    cond4 = False
    if lows and highs:
        # последний импульс: последний свинг-хай и ближайший свинг-лоу перед ним
        hi_i = highs[-1]
        prior = [i for i in lows if i < hi_i]
        if prior:
            lo_i = prior[-1]
            z = fib_zone(lo[lo_i], h[hi_i], c[-1])
            res["fib_zone"] = z
            res["impulse"] = (lo[lo_i], h[hi_i])
            if z is None:
                res["notes"].append("импульс не выражен, зона не строится")
            elif z[0] <= c[-1] <= z[1]:
                cond4 = True
                res["notes"].append(f"цена в зоне {z[0]:.2f}..{z[1]:.2f}")
            else:
                res["notes"].append(f"вне зоны {z[0]:.2f}..{z[1]:.2f}")
    res["conditions"]["fib_golden"] = cond4

    n = sum(1 for x in res["conditions"].values() if x)
    res["score"] = f"{n}/4"
    res["verdict"] = ("ВСЕ УСЛОВИЯ ЕСТЬ — сетап формально подтверждён"
                      if n == 4 else f"УСЛОВИЙ: {n}/4 — вход не подтверждён")
    return res


if __name__ == "__main__":
    sym = sys.argv[1] if len(sys.argv) > 1 else "BTCUSDT"
    iv = sys.argv[2] if len(sys.argv) > 2 else "15m"
    print(json.dumps(analyze(sym, iv), ensure_ascii=False, indent=2))
