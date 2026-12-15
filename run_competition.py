from datetime import date,timedelta
import sqlite3
import math
from features import engineer
from competition import model_matrix,prepare,FEATURES,experiment,validate,folds,HORIZONS


def check(full=False):
    bars = [(date(2020,1,1)+timedelta(days=i),100+i*.01+math.sin(i/9),100+i) for i in range(1600)]
    rows = []
    for day,r in list(engineer(bars).items())[-1255:]:
        r["excess_spy_1"]=0
        rows.append((day,r["close"],*(r[k] for k in FEATURES)))
    try:
        validate({"SPY":rows,"BAD":rows[1:]})
    except ValueError:
        pass
    else:
        raise AssertionError("Gap accepted")
    db = sqlite3.connect(":memory:")
    db.execute("attach database ':memory:' as ml")
    for h in HORIZONS:
        for phase,start,end in folds(len(rows),h):
            assert start-h-1+h<start
            if phase=="validation":
                assert end-1+h<len(rows)-252
    j = FEATURES.index("excess_spy_1")+2
    missing = list(rows[0])
    missing[j] = None
    legacy = {"SPY":[tuple(missing)]+rows[1:]}
    assert prepare(legacy)["SPY"] == rows[1:]
    assert len(prepare({"SPY":rows})["SPY"]) == len(rows)
    broken = rows.copy()
    broken[1] = (rows[1][0],*missing[1:])
    try:
        validate(prepare({"SPY":broken}))
    except ValueError as exc:
        assert "excess_spy_1" in str(exc)
    else:
        raise AssertionError("Interior null accepted")
    v = 2 + FEATURES.index("volume_change")
    sparse = [tuple(None if j == v and i < 298 else val for j,val in enumerate(r))
              for i,r in enumerate(rows)]
    matrix = model_matrix(sparse)
    assert matrix[:298,v-1].sum() == 0 and matrix[:,-1].sum() == 298
    assert len(validate({"SPY":rows,"KPLT":sparse})) == len(rows)
    if full:
        experiment(db,{"SPY":rows,"KPLT":sparse},full=True,sqlite=True)
        assert db.execute("select count(*) from ml.model_metrics").fetchone()[0] == 60
        print("Full offline checks passed")
        return
    for n in (1,2):
        run = experiment(db,{"SPY":rows},sqlite=True)
        count = sum(552-2*h for h in HORIZONS)
        assert db.execute("select count(*) from ml.predictions").fetchone()[0]==count*2*n
        assert db.execute("select count(*) from ml.model_metrics").fetchone()[0]==12*n
        assert not db.execute("select * from ml.predictions where trained_through>=origin_date").fetchall()
        assert db.execute("select count(*) from ml.model_registry where validation_winner").fetchone()[0]==3*n
        assert not db.execute("pragma ml.foreign_key_check").fetchall()
    print("Offline checks passed")


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run the synthetic MarketMind evaluation")
    parser.add_argument("--full", action="store_true", help="Include tree models and the ensemble")
    check(parser.parse_args().full)
