"""MarketMind AI: deterministic agents, no credentials or network required."""
import argparse
import json
import math
from dataclasses import asdict, dataclass
from statistics import mean

from marketmind import forecast, research


@dataclass(frozen=True)
class Evidence:
    model: str
    windows: int
    error: float
    baseline: float
    candidate: float


class ResearchAgent:
    def collect(self, prices):
        return research(prices)


class QuantAgent:
    models = {"trend": forecast, "mean": lambda history: mean(history[-10:])}

    def evaluate(self, prices, model):
        predict = self.models[model]
        errors, baseline = [], []
        for end in range(10, len(prices) - 4):
            target = prices[end + 4]
            errors.append(abs(target - predict(prices[end-10:end])))
            baseline.append(abs(target - prices[end-1]))
        return Evidence(model, len(errors), mean(errors), mean(baseline),
                        predict(prices[-10:]))


class RiskAgent:
    def decide(self, evidence):
        e = evidence
        if not all(map(math.isfinite, (e.error, e.baseline, e.candidate))):
            return False, "Nonfinite model output"
        if e.candidate <= 0:
            return False, "Nonpositive projection"
        if e.error >= e.baseline:
            return False, "No improvement over last close"
        return True, "Lower historical error than last close"


class ReportingAgent:
    def render(self, state):
        facts = state["facts"]
        lines = ["# MarketMind AI | Synthetic research", "",
                 f"**{state['decision']}** | Five observations ahead", "",
                 f"{facts['count']} closes, latest {facts['last']:.2f}, "
                 f"five-step change {facts['change']:+.2%}.", "",
                 "| Model | Windows | MAE | Baseline MAE | Review |",
                 "|---|---:|---:|---:|---|"]
        for row in state["reviews"]:
            lines.append(f"| {row['model']} | {row['windows']} | "
                         f"{row['error']:.3f} | {row['baseline']:.3f} | {row['reason']} |")
        if state["estimate"] is not None:
            lines.extend(["", f"Experimental estimate {state['estimate']:.2f}."])
        lines.extend(["", "## Decision log", ""])
        lines.extend(f"- {event}" for event in state["trace"])
        lines.extend(["", "Overlapping windows were used for model selection. "
                      "There is no independent test of predictive performance."])
        return "\n".join(lines)


class Supervisor:
    def __init__(self):
        self.research = ResearchAgent()
        self.quant = QuantAgent()
        self.risk = RiskAgent()
        self.reporter = ReportingAgent()

    def run(self, prices):
        prices = tuple(prices)
        facts = self.research.collect(prices)
        if not math.isfinite(facts["change"]):
            raise ValueError("Unrepresentable change")
        log = ["Research validated the closing prices."]
        state = dict(facts=facts, reviews=[], estimate=None, decision="ABSTAIN", trace=log)
        for model in ("trend", "mean"):
            log.append(f"Quant evaluated {model}.")
            evidence = self.quant.evaluate(prices, model)
            ok, reason = self.risk.decide(evidence)
            log.append(f"Risk reviewed {model}. {reason}.")
            row = asdict(evidence)
            del row["candidate"]
            state["reviews"].append(dict(row, reason=reason))
            if ok:
                state.update(estimate=evidence.candidate, decision="PASS")
                break
            if model == "trend":
                log.append("Supervisor requested one retry using the trailing mean.")
        log.append(f"Supervisor routed {state['decision']} to Reporting.")
        return state


def sample(scenario):
    if scenario == "flat":
        return [100]*80
    if scenario == "trend":
        return list(range(100, 180))
    return [100 + i*.2 + math.sin(i/3) for i in range(80)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", choices=["wave", "flat", "trend"], default="wave")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    team = Supervisor()
    state = team.run(sample(args.scenario))
    print(json.dumps(state, indent=2, allow_nan=False) if args.json else team.reporter.render(state))
