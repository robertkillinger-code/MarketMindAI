"""Static, offline report. Escape all model-supplied text."""
from html import escape
from pathlib import Path
from statistics import mean


def table(headers, rows):
    head = "".join(f"<th>{escape(h)}</th>" for h in headers)
    cells = "".join("<tr>"+"".join(f"<td>{escape(str(v))}</td>" for v in row)+"</tr>" for row in rows)
    return f"<section><table><tr>{head}</tr>{cells}</table></section>"


def report(rows):
    html = """<!doctype html><html lang=en><meta charset=utf-8>
    <meta name=viewport content="width=device-width, initial-scale=1">
    <title>MarketMind AI | Decision review</title>
    <style>body{max-width:1120px;margin:auto;padding:4%;background:#f5f6f0;color:#143c39;font:16px/1.5 system-ui}
    header{background:#143c39;color:white;padding:24px;border-radius:12px}
    h1,h2{font-family:Georgia}section{overflow:auto}table{width:100%;background:white;border-collapse:collapse}
    td,th{padding:12px;text-align:left;border-bottom:1px solid #dde8df;font-variant-numeric:tabular-nums}
    th{background:#d9ebe3}small{color:#adebd7}</style>
    <header><small>MARKETMIND AI / SYNTHETIC EXPERIMENT</small>
    <h1>Does review improve decisions?</h1>Each round starts with $10,000 and lasts 20 sessions.
    All prices and headlines are invented. Offline roles use rules.</header>
    <h2>Mean profit or loss in USD</h2>"""
    summary, audit, comparison = [], [], []
    for model in dict.fromkeys(r["model"] for r in rows):
        group = [r for r in rows if r["model"] == model]
        live = [r for r in group if r["arm"] == "memory"]
        blind = {r["day"]:r for r in group if r["arm"] == "blind"}
        def avg(key):
            return mean(r[key] for r in live)
        summary.append([model,len(live),*[f"{avg(k):+.2f}" for k in ("index","quant","manager_pnl","reviewed")],
                        f"{avg('reviewed')-avg('quant'):+.2f}"])
        eligible = [r for r in live if r["history"]]
        delta = [r["reviewed"]-blind[r["day"]]["reviewed"] for r in eligible]
        def original(hold):
            values = [r["manager_pnl"] for r in live if r["hold"] == hold]
            return f"{mean(values):+.2f}" if values else "â€”"
        comparison.append([model,sum(r["critic"]["hold"] for r in live),sum(r["hold"] for r in live),
                           original(False),original(True),len(delta),f"{mean(delta):+.2f}" if delta else "â€”"])
        for role in live[0]["seconds"]:
            flags = sum(role in r["critic"]["flags"] for r in live)
            audit.append([model,role,f"{mean(r['seconds'][role] for r in live):.6f}",
                          f"{flags}/{len(live)}" if role!="Critic" and model!="offline" else "â€”"])
    html += table(["Model","Rounds","Index","Quant","Manager","Reviewed","Reviewed âˆ’ quant"],summary)
    html += "<h2>Review and memory</h2>"+table(["Model","Critic holds","All holds","Pass P&L","Held idea P&L","Memory pairs","Memory âˆ’ blind ($)"],comparison)
    html += "<p>Held ideas show the original proposal. Memory pairs require available history. Overlapping rounds are descriptive only.</p>"
    html += "<h2>Agent audit</h2><p>Flags indicate suspected unsupported claims. They require human verification.</p>"
    html += table(["Model","Role","Mean seconds","Flagged outputs"],audit)
    html += "<h2>Decision ledger</h2>"+table(["Day","Input hash","Model","Arm","Proposed USD","Review","Critic rationale"],
        [[r["day"],r["digest"][:10],r["model"],r["arm"],r["manager"]["usd"],
          "HOLD" if r["hold"] else "PASS",r["critic"]["reason"]] for r in rows])
    return html+"</html>"


def write_report(rows):
    Path("dashboard.html").write_text(report(rows), encoding="utf-8")
