# How a model earns a forecast

**MarketMind AI · v0.7.0 · December 18, 2026**  
[Interactive walkthrough](https://marketmind-ai-results.pages.dev/#lab) · [Offline example](governance_demo.py) · [Project overview](README.md)

A model can beat a flat price forecast and still be worse than the one already in use. MarketMind asks challengers to clear both comparisons before they can issue a five-session forecast.

## Architecture

```mermaid
flowchart TD
    A[Market prices and index membership] --> B[Research planner]
    M[Prior trials and decisions] --> B
    B --> C[Hermes and local inference]
    C --> D[Python backtests]
    D --> M
    D --> E[Freeze shadow forecasts]
    E --> F[Score after target close]
    W[Issued forecasts] --> G[Independent replay]
    F --> G
    G --> H{All checks pass?}
    H -->|No| I[Keep weekly winner]
    H -->|Yes| J[Issue challenger forecast]
    J --> K[Monitor paired errors]
    K -->|Drift or verification failure| I
    K -->|Stable| J
```

### 1. Allocate research

Hermes is a local AI agent that proposes a testable explanation and a risk for each assigned experiment. Python controls the allowed signals and validates responses. A structured retry and predefined rules provide fallbacks. The planner can revisit promising signals at a different horizon. Rejected and protected ideas stay out of automatic selection.

The six signal families are momentum, reversal, sector trend, performance relative to SPY, volatility-adjusted trend and volume-confirmed trend. Each gets a share of the nightly research budget. S&P 500 membership and data availability change over time. Screening today's constituents in historical data can introduce survivorship bias.

### 2. Separate exploration from forward evidence

The lab tests 10-, 20-, 60- and 120-session lookbacks. It sets aside the most recent 126 sessions, skips windows with missing bars and compares mean absolute error (MAE) with an unchanged closing price. For a 5- or 10-session forecast, the basic momentum rule multiplies the trailing return by 0.25 times the horizon divided by the lookback.

Each of the four lookbacks needs at least 80 usable windows to classify a group. Zero positive lookbacks pauses that stock and signal for 63 market sessions. A single positive result remains exploratory. Two or more give the idea priority for a new test. Priority does not establish statistical significance.

A separate ledger freezes predictions before 9:15 a.m. Eastern and records their target sessions. A missing observation defers scoring. A revised starting price stops the challenger for inspection. Capacity is three new entrants per day and 30 concurrent challengers.

### 3. Make promotion reversible

| Check | Requirement |
| --- | --- |
| Eligibility | Existing production symbol and five-session horizon |
| Historical evidence | At least 150 windows, 3% lower MAE vs flat and adjusted p below 0.05 |
| Prospective evidence | 30 distinct scored forecasts and at least 3% lower MAE vs both flat and issued forecasts |
| Replay | Independently recompute inputs, dates, signals and outcomes before routing |
| Stability | No five-outcome window with MAE more than 5% worse than either comparison |
| Fallback | Keep calculating the weekly winner and preserve all past forecasts |

The historical significance check uses a one-sided binomial win test adjusted for the number of experiments in that run. This is a screen. It does not correct for every search across nights. Forward forecast periods overlap, and 30 outcomes are not 30 independent observations.

The morning job checks data and model identity before issuing a challenger forecast. Failed verification, an operator pause or excessive deterioration restores the weekly winner for future forecasts. A rollback leaves past predictions intact. Human operators control code, trading rules and overrides. All portfolios are simulated.

### 4. Keep operational data private

PostgreSQL jobs use separate roles. The public site receives selected reporting fields through a read-only connection. The private health view checks actual outputs independently of scheduler exit codes. A recovered run keeps its original failure history. The public example uses invented inputs and illustrates the numerical gates only.

## What was demonstrated

On December 18, a rehearsal scored 100 tests across 25 hypotheses. An isolated synthetic test exercised promotion and rollback. A separate expanded-league rehearsal screened 503 listings across 11 sectors, of which 500 had sufficient history. The original league retains its own standings. These exercises do not establish investment gains or a live model improvement.

## What comes next

Collect prospective outcomes, report sample sizes alongside comparisons and publish expanded-league standings only after accounting checks. Extending promotion beyond five sessions requires matching forecast horizons and separate validation.
