# MarketMind AI

**How do you know whether a forecast deserves credit?**

I’m Robert Killinger, an Atlanta-based analytics leader. I built MarketMind to follow a forecast from the data available when it was issued to the day its outcome can be checked. The platform brings together data engineering, local AI research, model evaluation and human review. Five simulated portfolio managers explore a separate question about how to act on those forecasts.

[Live dashboard](https://marketmind-ai-results.pages.dev/) · [Forward scorecard](https://marketmind-ai-results.pages.dev/#scorecard) · [Research Lab](https://marketmind-ai-results.pages.dev/#lab) · [Challengers](https://marketmind-ai-results.pages.dev/#challengers) · [Trading league](https://marketmind-ai-results.pages.dev/#league)

## v0.8.0 · Research intelligence and forecast reliability

Two scorecards can show identical totals even when one contains a duplicate forecast and a result recorded too early. Try the [ledger audit](ledger_demo.py) with Python 3.12. It runs offline using only the standard library.

```sh
python ledger_demo.py
python -m unittest -v
```

The first ledger passes. The second prints **REVIEW** and identifies both problems. Now change the first estimate from 10250 to 12000 cents. The original ledger still passes. The forecast got worse, but its record is still valid. To evaluate accuracy, compare its error with the error from predicting an unchanged price.

[Architecture and research workflow](RESEARCH.md) · [Release notes and roadmap](RELEASES.md) · [Model governance](GOVERNANCE.md)

## Inside the Decision Center

A reviewer can inspect a miss, ask for another test or record a decision. Here a five-session forecast missed by 4.2 percentage points. One useful follow-up is to check whether the same model consistently loses to the unchanged-price baseline on comparable forecasts.

![Decision Center showing a fictional forecast miss and review options](review.png)

*Offline rendering of the private React component with synthetic records and presentation styling. The public repository contains demonstrations. Production jobs, operational data and model settings stay private.*

## Rehearse model governance

The [governance walkthrough](GOVERNANCE.md) explains how research candidates move into evaluation and how a promotion can be reversed.


### Run a promotion and rollback rehearsal

With Python 3.12, run these commands from the repository root. They use synthetic returns and the standard library. No credentials, market feed or model download are needed.

```sh
python governance_demo.py
python -m unittest test_governance_demo
```

Change the forecast errors in [the example](governance_demo.py) to see why an impressive backtest can still fail. This public repository contains runnable demonstrations. The hosted system’s operational data, credentials and production jobs stay private.

## Try the AI committee

Run `python committee.py` with Python 3.12, then open `dashboard.html`. The 12-round simulation records both the original proposal and the reviewed decision. You can count losses avoided and opportunities missed. The [committee guide](COMMITTEE.md) covers the optional Ollama comparison with and without agent memory.

## What I learned

One model can earn its place on one ticker and lose it on another. In the historical run through December 14, 2026, Random Forest reduced five-session error for Apple but increased it for Microsoft. That is why MarketMind selects a model separately for every ticker and horizon.

| Five-session historical test | No change | Random Forest | Lower error |
| --- | ---: | ---: | --- |
| Apple | 2.730 pp | 2.665 pp | Random Forest |
| Microsoft | 3.675 pp | 4.093 pp | No change |

These are mean absolute return errors in percentage points across 247 overlapping forecasts per ticker. The observations share trading days. This example describes one historical test and says nothing about trading profits. The live dashboard updates independently.

## How it works

```mermaid
flowchart TD
    A[Daily closes and volume] --> B[Validate and compute features]
    B --> C[Weekly model selection]
    C --> D[Record daily forecasts and ranges]
    D --> E[Score after the target close]
    D --> F[Paper trading league]
    G[Chronos-2 and TimesFM 2.5] --> E
    E --> H[Public results]
    F --> H
```

The running system uses Python, PostgreSQL, local language models and scheduled jobs on Windows. A static Cloudflare Pages site presents the results. The public code below runs independently of those services.

| Component | Implementation |
| --- | --- |
| Research workflow | [Supervisor and four agents](agents.py) with a bounded retry, an audit trail and an abstain decision |
| Feature engineering | [Rolling features](features.py) with [tests for future data leakage](test_indicators.py) |
| Model selection | [Time-ordered validation and testing](competition.py) for 5, 20 and 60 sessions |
| Experiment tracking | [PostgreSQL schema](scorecard.sql) for runs, predictions, outcomes and model metrics |
| Reporting | [HTML and JavaScript template](dashboard_template.html) used by the public site. The private build inserts validated results at the `__RESULTS__` placeholder before rendering. |

## Run the offline demo

Use Python 3.12 from the repository root. The basic demo and unit tests use only the standard library.

```sh
python agents.py --scenario wave
python agents.py --scenario trend --json
python -m unittest -v
```

The wave example returns **ABSTAIN**. The model has to beat a baseline to justify publishing an estimate. See the [original example](demo.md) and [agent design](FRAMEWORK.md).

## Run the model competition

In a fresh virtual environment, install the optional dependencies. The runner generates synthetic sequences and stores the results in memory using SQLite. No account, API key or local database is needed.

```sh
python -m pip install -r requirements.txt
python run_competition.py
python run_competition.py --full
```

The first run checks Ridge against no change. The full run adds Random Forest, XGBoost and an ensemble. It also tests a second synthetic series with missing volume changes. Ticker names in this fixture are labels. The synthetic series cannot reproduce real market results.

### Reading the results

- **Selection** uses validation error. The final test period stays separate from that choice.
- **Forward scoring** keeps the model and estimate that were issued, even after retraining. A pending forecast has no known target close.
- **Challengers** compare only matched forecasts with the same timing. AI managers trade simulated portfolios with modeled costs.
- **Uncertainty** is measured by how often closing prices fall inside the displayed bands. An 80% range is a coverage target, not an expected 80% price move.

The public repository contains the reproducible research examples and dashboard template. Data feeds, credentials, deployment jobs, private reports and operational databases stay outside this repository. All trading is simulated.

Built by Robert Killinger.
