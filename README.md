# MarketMind AI

Can a forecasting model earn its place in a research report? This first experiment gives a simple model the chance to fail before publishing an estimate.

## Run locally

Python 3.12, standard library only. From the repository root run:

    python marketmind.py
    python -m unittest -v

The demo runs offline with synthetic data. It requires no credentials, network access or database.

## Read the experiment

[Example output](demo.md) uses 80 synthetic observations. Change is a fractional five-step return. At each cutoff the model fits a line to ten known closes and predicts five observations ahead. The reviewer compares mean absolute error (MAE) with carrying forward the last close. A tie, worse error or nonpositive projection returns null.

The demo abstains. Across 66 overlapping windows, the trend error averages 1.84 price units versus 1.21 for the baseline. These windows are dependent and used for model selection. No independent performance claim or investment recommendation follows.

## Architecture and roadmap

The current Python supervisor runs validation, forecasting, review and reporting in sequence. LLM agents are planned.

1. Add read-only PostgreSQL input from analytics.daily_stock_returns with symbol, date and data freshness checks.
2. Add a research agent that records SEC filing URLs, accession numbers and publication dates for every claim.
3. Introduce conditional supervisor routing with one bounded retry, an audit trail and a separate untouched evaluation period.
4. Compare 5, 20 and 60 session horizons and expose the review history in Power BI.

## Development

Use short feature branches and pull requests. Include a regression test for each behavior change. GitHub Actions runs the tests and offline demo. Keep credentials, raw data and generated reports outside version control.
