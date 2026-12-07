# MarketMind AI
## Five-agent offline research demo

Run from the repository root with Python 3.12. No packages, credentials or network access are required.

    python agents.py
    python agents.py --scenario trend --json
    python agents.py --scenario flat
    python -m unittest -v

The default wave example rejects both models. The rising trend passes immediately. Flat prices demonstrate why a tie leads to abstention. See test_agents.py for a repeating cycle that passes on retry.

## Who decides?

1. Research checks the synthetic closes and measures five-step change.
2. Quant fits a trend on ten observations at each cutoff and forecasts five steps ahead.
3. Risk requires lower mean absolute error than carrying forward the last close and a positive finite estimate.
4. The supervisor requests one trailing-mean retry if the trend fails. It withholds the estimate if both fail.
5. Reporting turns the decision, model comparisons and routing history into Markdown. Use --json for the same evidence as structured data.

PASS is a model screening result. Overlapping evaluation windows are reused for selection. Independent validation is still needed. These agents follow deterministic rules. No language model, external data or trading connection is active.

The original single-model experiment remains available through marketmind.py and demo.md.
