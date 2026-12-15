"""Point-in-time features for ordered close and volume observations."""
from datetime import date, timedelta
from statistics import fmean, stdev
import math




def cutoff(day):
    return day.replace(year=day.year-5, day=28 if (day.month, day.day)==(2,29) else day.day)


def engineer(bars):
    prices, volumes, returns = [], [], []
    ema, output = {}, {}
    gain = loss = signal = 0
    for d, p, v in bars:
        if not math.isfinite(p) or p <= 0 or v < 0 or (output and d <= next(reversed(output))):
            raise ValueError("Invalid bar order or value")
        if prices:
            delta = p-prices[-1]
            returns.append(delta/prices[-1])
            n = min(14, len(returns))
            gain += (max(delta,0)-gain)/n
            loss += (max(-delta,0)-loss)/n
        prices.append(p)
        volumes.append(v)
        row = dict(close=p, volume=v)
        for n in (1,5,10,20,60):
            row[f"ret_{n}"] = p/prices[-1-n]-1 if len(prices)>n else None
        for n in (12,20,26,50,200):
            if len(prices) == n:
                ema[n] = fmean(prices)
            elif len(prices)>n:
                ema[n] += 2*(p-ema[n])/(n+1)
            row[f"ema_{n}"] = ema.get(n)
            row[f"sma_{n}"] = fmean(prices[-n:]) if len(prices)>=n else None
        row["rsi_14"] = (100*gain/(gain+loss) if gain+loss else 50) if len(returns)>=14 else None
        row["macd"] = row["signal_9"] = None
        if 26 in ema:
            m = row["macd"] = ema[12]-ema[26]
            signal += (m-signal)/min(5,len(prices)-25)
            if len(prices)>=34:
                row["signal_9"] = signal
        if len(prices)>=20:
            width = 2*stdev(prices[-20:])
            row.update(band_upper=row["sma_20"]+width, band_lower=row["sma_20"]-width)
        if len(returns)>=20:
            row["volatility_20"] = stdev(returns[-20:])*math.sqrt(252)
        if len(volumes)>1 and volumes[-2]:
            row["volume_change"] = v/volumes[-2]-1
        if len(prices)>=252:
            row.update(from_high=p/max(prices[-252:])-1, from_low=p/min(prices[-252:])-1)
        output[d] = row
    return output
