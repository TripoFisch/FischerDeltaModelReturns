"""Check topology, water gates, aggregate identities and the signed projection rule."""
import numpy as np
from grade_river import (HERE,CASES,CONTROL,DAYS,PATHS,LOCATIONS,NAMES,TAGS,UPPER,LOWER,
                         GROUPS,PERIODS,read,rollup,conclusion,means,field_order,vector)
from audit_river import CHANNELS,NODES,LIMIT,partition
from verify_projection import match
from grade_sections import rows


def typed(name):
    for row in rows(HERE/(name+".csv")):
        for k,v in row.items():
            if k in ("day","path","coverage","location","method","scale","period"):
                continue
            if k in ("eligible","closed"):
                assert v in ("True","False")
                row[k] = v=="True"
            elif k in ("n","first_week","second_week"):
                row[k] = int(v)
            else:
                row[k] = float(v) if v else None
        yield row


def tests():
    data = np.arange(220.)[:,None]
    hold = np.ones(220,dtype=bool)
    hold[110] = False
    adjusted = means(data,hold)
    assert len(adjusted)==21
    assert adjusted[0]==49.5 and adjusted[-1]==169.5
    assert adjusted[10]==59.5 and adjusted[11]==160.5
    measured = np.array([[120.,80.,30.,10.],[150.,80.,50.,20.]])
    model = measured+np.array([[5.,-5.,10.,0.],[8.,2.,-2.,5.]])
    rates = np.zeros((len(model),len(TAGS)))
    rates[:,-1] = [0.,3.]
    assert tuple(PATHS["upper"][1])==UPPER and tuple(PATHS["lower"][1])==LOWER
    row = field_order("upper",model,measured,rates)
    np.testing.assert_array_equal(row[:,:4],[[10.,5.,5.,0.],[3.,8.,-2.,-3.]])
    result = vector(row)
    assert result["norm"]==109. and result["account"]==-9.
    assert len(PERIODS["later"])==4


def proof():
    seal = read(HERE/"receipt.json")
    nodes = seal["graph"]["nodes"]
    assert set(nodes)=={str(i) for i in NODES}
    channels = seal["graph"]["channels"]
    assert set(channels)=={str(i) for i in CHANNELS}
    controls = read(CONTROL/"receipt.json")["locks"]
    for d in DAYS:
        for m in NAMES:
            rec = seal["records"][d][m]
            assert rec["day"]==d and rec["method"]==m
            assert rec["steps"]==3*controls[d]["n"]
            assert rec["water"]==CASES[d]["water_sha256"]
            assert rec["control"]==controls[d]["records"][m]["projection"]
            for path,(js,_) in PATHS.items():
                conditions = [rec["checks"]["node"][str(j)] for j in js]
                for entries in partition(path,"midpoint").values():
                    for ch in entries:
                        bounds = rec["checks"]["channel"][str(ch)]
                        conditions += [bounds[k] for k in ("table","native")]
                for step in conditions:
                    assert step["passed"]==(step["absolute_m3"]<=LIMIT*step["through_m3"])
                    assert abs(step["total_m3"])<=step["absolute_m3"]+1.e-5
                assert rec["passes"][path]==all(item["passed"] for item in conditions)
    return seal["records"]


def verify():
    tests()
    locks = proof()
    support = list(typed("coverage"))
    assert len(support)==len(DAYS)*len(GROUPS)
    eligible = set()
    for row in support:
        assert row["n"]==row["first_week"]+row["second_week"]
        ok = row["n"]>=1008 and min(row["first_week"],row["second_week"])>0
        assert row["eligible"]==ok
        if ok:
            positions = LOCATIONS if row["path"]=="upper" else ("midpoint",)
            eligible.update((row["day"],row["path"],row["coverage"],m,pos) for m in NAMES for pos in positions)
    data = list(typed("windows")) if eligible else []
    direct = set()
    for row in data:
        d,m,path = row["day"],row["method"],row["path"]
        assert row["closed"]==locks[d][m]["passes"][path]
        norm = row["norm"]
        assert abs(row["n"]*row["error_rms"]**2-norm)<1.e-8*max(1.,norm)
        assert abs(row["upstream"]+row["continuation"]+row["account"]-norm)<1.e-8*max(1.,norm)
        if row["period"]=="full" and row["scale"]=="raw":
            direct.add((d,path,row["coverage"],m,row["location"]))
        if row["error_mean"] is not None:
            assert abs(row["total_mean"]-row["external_mean"]+row["nodes_mean"]-row["balance_mean"])<1.e-8
            assert abs(row["target_mean"]-row["measured_mean"]-row["error_mean"])<1.e-8
    assert direct==eligible
    summary = list(rollup(data))
    if data:
        match([dict(r,closed=str(r["closed"])) for r in summary],HERE/"pooled.csv")
    assert conclusion(data,summary,support)==read(HERE/"decision.json")
    print("Water gates, matched samples, error accounting, complete trailing windows and votes verified.")


if __name__=="__main__":
    verify()
