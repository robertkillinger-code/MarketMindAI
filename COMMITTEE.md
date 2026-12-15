# MarketMind AI committee experiment

**Does an AI review improve a decision?** MarketMind records the proposal before review, the decision after review and the outcome of each. That makes it possible to count both losses avoided and opportunities missed.

[Run the experiment](#quick-start) · [Inspect the committee](committee.py) · [Explore the original workflow](FRAMEWORK.md)

## Quick start

Use Python 3.12 in the repository root. The default run needs only the standard library and generates its own fictional data.

    python committee.py
    python -m unittest -v

Open **dashboard.html** in a browser. The first run simulates 12 rounds. The report compares an index, a quantitative rule, the manager and the reviewed decision. It also shows review rates, agent timings, matched memory trials and individual decisions.

## How a decision moves through the committee

```mermaid
flowchart TD
    A[Quant analyst] --> D[Portfolio manager]
    B[Fundamental analyst] --> D
    C[Research analyst] --> D
    M[(Mature outcomes)] --> D
    D --> E[Critic and allocation rules]
    E -->|Pass| F[Simulate proposed stake]
    E -->|Hold| G[Stay in cash]
    F --> H[Score after 20 sessions]
    G --> H
    H --> M
```

The offline roles follow explicit rules, so you can inspect the scoring before adding a language model. The optional Ollama mode sends each role its own prompt and structured inputs. A Python rule holds full-budget allocations and nonpositive forecasts even if the critic passes them.

## Compare local language models

With Ollama running locally, use model names from `ollama list`. Replace either example tag with an installed model. Start small because each round makes ten calls per model.

    python committee.py --models qwen3.5:9b gemma4:12b --rounds 4 --db comparison.sqlite

Every model sees the same synthetic facts for a given day. The hash identifies those facts. Each model runs once with its own recent history and once without memory. The manager receives up to three completed outcomes. The first eligible memory comparison is round four. Model outputs can vary even at temperature zero. The critic flags suspected unsupported claims, which require human review.

SQLite keeps completed trials locally. Reruns reuse them. Choose a fresh database after changing prompts, model versions or evaluation logic. The HTML report is regenerated on each successful run. Neither file belongs in version control.

## How to interpret the scorecard

- Each round starts with a separate $10,000. The quantitative rule invests the full amount when a simple momentum forecast is positive. The manager may size a smaller position.
- The simulated entry is the next close. All strategies exit 20 sessions after entry. Uninvested cash earns zero. The simulation omits transaction costs and dividends.
- Compare reviewed P&L with the manager to measure the combined effect of the critic and rules. Compare reviewed P&L with quant to evaluate the whole process. Different exposure levels can explain differences.
- A held idea retains its hypothetical P&L so you can inspect what the review prevented. Rounds overlap. Synthetic outcomes cannot establish an investment edge.

## Public demo and local research

The public edition uses generated prices, financial indicators and headlines, a Python coordinator and SQLite. The separate local research system uses PostgreSQL, LangGraph, market feeds and filings. This repository excludes operational data, credentials, private prompts, scheduled jobs and brokerage connections.

## Earlier experiments

- Run `python marketmind.py` to compare a five-step trend forecast with an unchanged-price baseline. See [example output](demo.md).
- Run `python agents.py --scenario trend --json` to inspect the [bounded retry and audit workflow](FRAMEWORK.md).

## Development

Use short feature branches and pull requests. Add regression tests for changes. Keep generated reports, local databases and credentials outside version control.
