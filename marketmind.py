"""Offline synthetic research prototype."""
import json
import math
from statistics import mean


def research(prices):
    if len(prices) < 30 or not all(math.isfinite(p) and p > 0 for p in prices):
        raise ValueError("Expected at least 30 positive finite closes")
    return dict(count=len(prices), last=prices[-1], change=prices[-1]/prices[-6]-1)


def forecast(history):
    # Least-squares line on the last ten observations, projected five ahead.
    y = history[-10:]
    slope = sum((i-4.5)*v for i, v in enumerate(y))/82.5
    return mean(y) + 9.5*slope


def review(prices):
    errors, baseline = [], []
    for stop in range(10, len(prices)-4):
        actual = prices[stop+4]
        errors.append(abs(actual-forecast(prices[:stop])))
        baseline.append(abs(actual-prices[stop-1]))
    candidate = forecast(prices)
    accepted = mean(errors) < mean(baseline) and candidate > 0
    return dict(windows=len(errors), trend_mae=mean(errors),
                flat_mae=mean(baseline), estimate=candidate if accepted else None)


def report(facts):
    body = json.dumps(facts, indent=2)
    result = f"# MarketMind AI | Synthetic demo\n\n```json\n{body}\n```\n"
    return result


def run(prices):
    facts = research(prices)
    facts.update(review(prices))
    return report(facts)


if __name__ == "__main__":
    print(run([100 + i*.2 + math.sin(i/3) for i in range(80)]))
