# How MarketMind reviews a forecast

MarketMind uses Python and PostgreSQL for the data and forecasting work. The private dashboard uses Next.js and TypeScript. The diagram shows the responsibilities of the deployed system. The public demos exercise individual decisions offline.

```mermaid
flowchart TD
    A[Prices and trading calendar] --> B[Features and forecast selection]
    B --> C[Issued forecast ledger]
    A --> D[Verified closes]
    C --> E[Settlement and reconciliation]
    D --> E
    E --> F[Public scorecard]
    E --> G[Private review queue]
    H[SEC filings and company profiles] --> I[Hermes research agent]
    J[Premarket context] --> I
    G --> I
    I --> K[Research Lab experiments]
    K --> L[Challenger evaluation]
    L --> M[Promotion review]
    M -->|Approved changes for future forecasts| B
```

## From a miss to a research question

![Synthetic Decision Center queue with two misses and one model disagreement](queue.png)

*Offline view of the review queue with synthetic examples and presentation styling.*

1. **Check the record.** ALFA was forecast to gain 2.5% but fell 1.7% in the example. Confirm the original issue date, target trading session and close before treating the 4.2 percentage point gap as model error. The [demo](ledger_demo.py) uses session indices so weekends never count as sessions.
2. **Ask a narrower question.** Would the unchanged-price forecast have done better? Here its error is 1.7 percentage points. A single miss motivates a test. It cannot justify replacing the model.
3. **Collect evidence.** Hermes is a local AI research agent. It can propose follow-ups using prior attempts and company evidence. Document tasks constrain selections to supplied references. SEC filings and premarket events can inform a hypothesis. Historical evaluation must exclude information unavailable at issue time.
4. **Run a comparison.** The Research Lab tests candidate signals. Model management tracks available models, benchmarks and resource requirements. Compare forecasts for the same symbol, issue session and horizon. Record failed attempts so the next investigation can change a specific assumption.
5. **Review the outcome.** The Decision Center separates a comment from a request for more testing. A candidate can be evaluated in shadow mode while the existing forecast remains on record. See [promotion and rollback](GOVERNANCE.md) for the separate governance decision.

## Reading the evidence

| Question | Evidence to inspect |
| --- | --- |
| Did the system record a forecast correctly? | Unique issue record, matching target session and independently checked close |
| Did it improve on the baseline? | Matched forward errors by symbol and 5, 20 or 60 trading sessions |
| Did a research idea generalize? | Outcomes after selection, with pending results kept separate |
| Did the trading strategy improve? | Simulated portfolio results including costs and exposure |

The demo assumes one forecast per symbol, issue session and horizon. It keeps the first occurrence when counting duplicates and flags the ledger for review. A production comparison across models also needs model identity. The demo neither repairs records nor certifies the live scorecard.
