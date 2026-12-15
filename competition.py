"""Point-in-time return evaluation. One transaction per experiment."""
import hashlib, json, uuid, sys
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
import numpy as np


ROOT = Path(__file__).resolve().parent
FEATURES = "ret_1 ret_5 ret_10 ret_20 ret_60 rsi_14 volatility_20 volume_change from_high from_low excess_spy_1 sma_20 sma_50 sma_200 ema_20 macd signal_9 band_upper band_lower".split()
MODEL_FEATURES = FEATURES + ["volume_change_missing"]
DDL = (ROOT/"scorecard.sql").read_text()
HORIZONS = (5,20,60)


def prepare(data):
    # Older snapshots omit the first excess return after the five-year slice.
    j = 2 + FEATURES.index("excess_spy_1")
    spy = data["SPY"]
    if spy and all(rows and rows[0][0] == spy[0][0] and rows[0][j] is None
                   for rows in data.values()):
        print("Skipping shared initial excess-return warm-up session", spy[0][0])
        return {k: rows[1:] for k, rows in data.items()}
    return data


def model_matrix(rows):
    a = np.array([r[1:] for r in rows], dtype=float)
    j = 1 + FEATURES.index("volume_change")
    missing = np.array([r[j+1] is None for r in rows])
    a[missing,j] = 0.0
    return np.column_stack((a, missing.astype(float)))


def validate(data):
    days = [r[0] for r in data["SPY"]]
    if len(days)<800 or days != sorted(set(days)) or days[-1]>date.today():
        raise ValueError("Invalid SPY session history")
    for symbol, rows in data.items():
        if [r[0] for r in rows] != days:
            raise ValueError(f"{symbol}: session mismatch against SPY")
        a = model_matrix(rows)
        if a[:,-1].sum():
            print(symbol, int(a[:,-1].sum()), "undefined volume changes flagged; price rows retained")
        bad = ~np.isfinite(a)
        bad[:,0] |= a[:,0] <= 0
        bad[:,6] |= (a[:,6] < -1e-10) | (a[:,6] > 100+1e-10)
        if bad.any():
            i,j = np.argwhere(bad)[0]
            field = (["close"]+FEATURES)[j]
            raise ValueError(f"{symbol} {days[i]}: invalid {field}={rows[i][j+1]!r} ({bad.sum()} invalid cells)")
        if not np.allclose(a[1:,1],a[1:,0]/a[:-1,0]-1,atol=1e-7):
            raise ValueError(f"{symbol}: inconsistent daily returns")
    return days


def folds(n,h):
    boundary = n-252
    for start in range(boundary-300,boundary,100):
        yield "validation",start,min(start+100,boundary-h)
    yield "test",boundary,n-h


def fit(x,p,h,start,end,full):
    # Last training label is observed on the session before the first forecast.
    train = x[:start-h]
    y = p[h:start]/p[:start-h]-1
    mu, sd = train.mean(0), train.std(0)
    sd[sd<1e-10] = 1
    z = (train-mu)/sd
    w = np.linalg.solve(z.T@z+10*np.eye(x.shape[1]),z.T@(y-y.mean()))
    out = {"baseline":np.zeros(end-start),"ridge":(x[start:end]-mu)/sd@w+y.mean()}
    weights = {"ridge":("absolute standardized coefficient",abs(w))}
    if full:
        from sklearn.ensemble import RandomForestRegressor
        from xgboost import XGBRegressor
        models = {"forest":RandomForestRegressor(n_estimators=100,max_depth=5,min_samples_leaf=10,random_state=42,n_jobs=2),
                  "xgb":XGBRegressor(n_estimators=100,max_depth=3,learning_rate=.04,random_state=42,n_jobs=2)}
        for name, model in models.items():
            model.fit(train,y)
            out[name] = model.predict(x[start:end]).astype(float)
            weights[name] = ("tree importance",model.feature_importances_)
        out["ensemble"] = (out["ridge"]+out["forest"]+out["xgb"])/3
    if any(not np.isfinite(v).all() for v in out.values()):
        raise ValueError("Invalid prediction")
    for name, values in out.items():
        if (values < -1).any():
            print(name, int((values < -1).sum()), "returns bounded at total loss")
            out[name] = np.maximum(values, -1.0)
    return out,weights


def setup(db, sqlite=False):
    cur = db.cursor()
    for sql in DDL.split(";"):
        if sql.strip() and not (sqlite and ("CREATE SCHEMA" in sql or "CREATE OR REPLACE VIEW" in sql)):
            cur.execute(sql.replace("REFERENCES ml.", "REFERENCES ") if sqlite else sql)

def experiment(db,data,full=False,sqlite=False):
    data = prepare(data)
    days = validate(data)
    run = str(uuid.uuid4())
    cur = db.cursor()
    if sqlite:
        setup(db, sqlite=True)

    def save(table,rows):
        if rows:
            markers = ",".join(["?" if sqlite else "%s"]*len(rows[0]))
            cur.executemany(f"INSERT INTO ml.{table} VALUES ({markers})",rows)

    config = dict(return_floor=-1.0,features=MODEL_FEATURES,volume_null_policy="zero plus indicator",full=full,numpy=np.__version__,python=sys.version,
                  code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  seed=42,first=str(days[0]),sessions=len(days),symbols=list(data))
    if full:
        import sklearn,xgboost
        config.update(sklearn=sklearn.__version__,xgboost=xgboost.__version__)
    digest = hashlib.sha256(json.dumps(data,default=str,sort_keys=True).encode()).hexdigest()
    save("model_runs",[(run,datetime.now(timezone.utc).isoformat(),digest,json.dumps(config),str(days[-1]))])
    for symbol,rows in data.items():
        a = model_matrix(rows)
        p,x = a[:,0],a[:,1:].copy()
        x[:,FEATURES.index("sma_20"):len(FEATURES)] /= p[:,None]
        for h in HORIZONS:
            predictions,actuals,metrics = [],[],[]
            errors = {}
            for phase,start,end in folds(len(days),h):
                out,weights = fit(x,p,h,start,end,full)
                for i in range(start,end):
                    actuals.append((run,symbol,h,str(days[i]),str(days[i+h]),float(p[i+h]),float(p[i+h]/p[i]-1)))
                for name,values in out.items():
                    for i,v in enumerate(values,start):
                        predictions.append((run,symbol,h,name,phase,str(days[i]),str(days[start-1]),float(p[i]),float(v),float(p[i]*(1+v))))
                        errors.setdefault((phase,name),[]).append((float(v-(p[i+h]/p[i]-1)),float(p[i])))
            scores = {key:float(np.mean(np.abs(np.array(items)[:,0]))) for key,items in errors.items()}
            winner = min(out,key=lambda name:scores["validation",name])
            save("model_registry",[(run,symbol,h,k,k==winner) for k in out])
            for (phase,name),items in errors.items():
                e,price = np.array(items).T
                base = scores[phase,"baseline"]
                mae = scores[phase,name]
                metrics.append((run,symbol,h,name,phase,len(e),float(np.mean(abs(e)*price)),mae,
                                float(np.sqrt(np.mean(e**2))),1-mae/base if base else None))
            save("model_metrics",metrics)
            save("predictions",predictions)
            save("prediction_actuals",actuals)
            save("feature_importance",[(run,symbol,h,k,f,method,float(v)) for k,(method,values) in weights.items()
                                       for f,v in zip(MODEL_FEATURES,values)])
            print(symbol,h,winner,"test return MAE",format(scores["test",winner],".3%"),
                  "baseline",format(scores["test","baseline"],".3%"),flush=True)
    return run
