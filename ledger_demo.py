"""Reconcile a synthetic forecast ledger against an independent session calendar."""
from collections import Counter
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Forecast:
    symbol: str
    issued: int  # Index into trading sessions, starting at zero
    horizon: int
    target: int
    estimate: int  # Prices in cents
    actual: int | None = None


def audit(rows, closes, as_of, published):
    """One model per symbol, issue session and horizon. Return all review flags."""
    issues, seen = [], set()
    issued, settled = Counter(), Counter()
    for row in rows:
        key = row.symbol, row.issued, row.horizon
        if key in seen:
            issues.append((key, "duplicate forecast"))
            continue
        seen.add(key)
        if not 0 <= row.issued <= as_of or row.horizon <= 0:
            issues.append((key, "invalid issue session or horizon"))
            continue
        h = row.horizon
        issued[h] += 1
        target = row.issued + h
        if row.target != target:
            issues.append((key, "wrong target session"))
        if target > as_of:
            if row.actual is not None:
                issues.append((key, "premature settlement"))
            continue
        close = closes.get((row.symbol, target))
        if close is None:
            issues.append((key, "missing reference close"))
        elif row.actual is None:
            issues.append((key, "overdue settlement"))
        elif row.actual != close:
            issues.append((key, "close mismatch"))
        elif row.target == target:
            settled[h] += 1

    for h in sorted(issued.keys() | published.keys()):
        expected = issued[h], settled[h]
        if published.get(h) != expected:
            issues.append((h, f"expected issued/settled {expected}, got {published.get(h)}"))
    return issues


if __name__ == "__main__":
    first = Forecast("ALFA", 0, 5, 5, 10250, 9830)
    pending = Forecast("ALFA", 0, 20, 20, 10400)
    closes = {("ALFA", 5): 9830}
    summary = {5: (1, 1), 20: (1, 0)}
    for name, rows in [
        ("Original", [first, pending]),
        ("Corrupted", [first, first, replace(pending, actual=10100)]),
    ]:
        flags = audit(rows, closes, 5, summary)
        print(name, "REVIEW" if flags else "PASS")
        for key, reason in flags:
            print(" ", key, reason)
