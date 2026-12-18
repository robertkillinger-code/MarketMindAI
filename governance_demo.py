"""Offline numerical illustration. Synthetic fractional returns only."""
from math import isfinite

def gain(rows, comparator):
    """Percent reduction in absolute error vs a specified comparison."""
    error = sum(abs(actual - candidate) for actual, candidate, _ in rows)
    base = sum(abs(row[0] - row[comparator]) if comparator else abs(row[0])
               for row in rows)
    if base <= 0 or not isfinite(base + error):
        raise ValueError("Undefined error comparison")
    return 100 * (1 - error / base)

def stable(rows):
    for end in range(5, len(rows) + 1):
        window = rows[end - 5:end]
        if any(gain(window, c) < -5.00000001 for c in (0, 2)):
            return False
    return True

def decision(rows, windows, historical_gain, adjusted_p, *, verified, live=False):
    """Each row is (actual return, challenger forecast, weekly forecast)."""
    fallback = "ROLL BACK" if live else "HOLD"
    if not verified or len(rows) < (5 if live else 30):
        return fallback
    try:
        if not stable(rows):
            return fallback
        if live:
            return "RETAIN"
        if (windows >= 150 and isfinite(historical_gain) and historical_gain >= 3
                and 0 <= adjusted_p < 0.05 and min(gain(rows, c) for c in (0, 2)) >= 3):
            return "PROMOTE"
    except ValueError:
        return fallback
    return fallback

# Deliberately simple data to make the decision reproducible.
SHADOW = [(s * 0.01, s * 0.006, s * 0.003) for s in (1, -1) * 15]
DRIFT = [(0.01, -0.004, 0.007)] * 5

if __name__ == "__main__":
    print("Synthetic rehearsal only")
    print("Incomplete evidence", decision(SHADOW[:10], 160, 4, 0.01, verified=True))
    print("Qualified challenger", decision(SHADOW, 160, 4, 0.01, verified=True))
    print("After deterioration", decision(DRIFT, 160, 4, 0.01, verified=True, live=True))
