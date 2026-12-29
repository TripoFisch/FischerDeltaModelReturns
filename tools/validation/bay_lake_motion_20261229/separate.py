"""Split squared conductivity error into squared bias and error variance."""
from hashlib import sha256
import json
from math import sqrt
import os
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
VAL = Path(os.environ.get("VAL", HERE.parent)).resolve()
ORDERS = ("mixed", "recent", "oldest")
BANDS = ("whole", "d1-2", "d3-5", "d6-10", "d11-14", "week2", "d14")
GROUPS = dict(cut=["DGL", "GLE", "GLC"], lake=["EMM", "ANH", "CSE"],
              west=["OBI", "VCU", "GLC"], joint=["all"])


def squares(row, key):
    b = row["bias"] + (row["shift"] if key == "after" else 0.)
    err = row[key]**2
    v = err-b*b
    assert v >= -1.e-10*max(err, 1.)
    return [err, b*b, max(0., v)]


def compare(rows):
    if not rows:
        return {"periods": 0}
    out = {"periods": len(rows)}
    x = [squares(v, "prior") for v in rows]
    y = [squares(v, "after") for v in rows]
    for j, label in enumerate(("total", "mean", "variable")):
        p = [u[j] for u in x]
        q = [v[j] for v in y]
        out[label] = dict(prior=sqrt(mean(p)), after=sqrt(mean(q)),
                          delta_square=mean(v-u for u,v in zip(p,q,strict=True)),
                          lower=sum(v<u for u,v in zip(p,q,strict=True)),
                          higher=sum(v>u for u,v in zip(p,q,strict=True)))
    delta = {k:out[k]["delta_square"] for k in ("total","mean","variable")}
    assert abs(delta["total"]-delta["mean"]-delta["variable"]) < 1.e-7
    return out


def main():
    assert sys.argv[1:] in (["--assemble"], ["--public"])
    data = (HERE/"exchange-records.json").read_bytes()
    prior = (VAL/"bay_lake_exchange_20261229"/"exchange-records.json").read_bytes()
    records = json.loads(data)
    earlier = json.loads(prior)
    assert len(records) == 6 and set(records) == set(earlier)
    inputs = {name:sha256(blob).hexdigest() for name,blob in
              [("exchange-records.json",data), ("previous-exchange-records.json",prior),
               ("separate.py",Path(__file__).read_bytes())]}
    result = {"inputs":inputs, "early":{}, "arms":{}}
    for loc, sites in GROUPS.items():
        for law in ORDERS:
            name = loc+"_"+law
            table = result["arms"][name] = {}
            for band in BANDS:
                table[band] = {}
                for site in sites:
                    rows = [v for runs in records.values()
                            for s,v in runs[name]["bands"][band].items()
                            if v["n"]>=24 and (site=="all" or s==site)]
                    table[band][site] = compare(rows)
            if loc=="joint":
                assert table["whole"]["all"]["periods"]==233
    fixed = earlier["aug19"]["cut"]["bands"]["d1-2"]["DGL"]
    assert fixed["n"]>=24
    result["early"]["fixed"] = compare([fixed])
    for law in ORDERS:
        row = records["aug19"]["cut_"+law]["bands"]["d1-2"]["DGL"]
        assert all(row[k]==fixed[k] for k in ("n","bias","prior"))
        result["early"][law] = compare([row])
    path = HERE/"components.json"
    payload = json.dumps(result, separators=(",",":"),allow_nan=False)+"\n"
    if sys.argv[1:] == ["--assemble"]:
        path.write_bytes(payload.encode())
    else:
        assert path.read_bytes()==payload.encode()
        print("error components matched",len(result["arms"]),len(BANDS))


if __name__=="__main__":
    main()
