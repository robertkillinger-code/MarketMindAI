# Public release notes

## v0.8.0 · December 29, 2026

- Added an [offline ledger audit](ledger_demo.py) and [regression tests](test_ledger_demo.py) covering duplicate issues, target dates, settlement timing, reference prices and horizon totals.
- Documented the [research lifecycle](RESEARCH.md), from company evidence and premarket context through challenger testing and human review.
- Added two synthetic views of the private Decision Center so readers can follow a forecast miss into review without connecting to a live service.

This release updates the public examples and documentation. It makes no claim of improved accuracy, investment returns or resolution of live data discrepancies.

### Proposed next steps

1. Extend the audit example to compare multiple model versions on matched forecasts.
2. Demonstrate how publication timestamps prevent a later filing from entering an earlier backtest.
3. Show how a rejected hypothesis can be revised and evaluated on fresh observations.

## v0.7.0 · December 18, 2026

Introduced the [governance rehearsal](governance_demo.py) and documented research allocation, challenger evaluation and rollback.
