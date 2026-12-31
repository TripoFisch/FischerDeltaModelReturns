"""Validate Ryer's matched summaries and sensitivity support without raw time series."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")


def rows(name,folder=HERE):
    with (folder/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def verify():
    src = json.loads((HERE/"sources.json").read_bytes())
    assert set(src["checks"])==set(DAYS)
    assert src["section"]["station_distance_m"]<35.
    for p in src["section"]["sources"].values():
        assert p["channel"]==398 and p["offset_m"]<p["next_offset_m"]
    archive = HERE.parent/"prospect_reference_20261231"
    ref = {(r["start"],r["station"],r["field"],r["method"]):r for r in rows("starts",archive)
           if r["method"] in ("base","dsm","weighted") and r["period"]=="all" and r["supported"]=="True"}
    fields = {}
    for r in rows("paired"):
        d,label,key,m = r["day"],r["site"],r["field"],r["method"]
        k = (d,label,key,m)
        assert d in DAYS
        if r["mask"]=="full":
            assert int(r["model_minutes"])==0
            if m in ("base","dsm","dsm_weighted"):
                old = ref[d,label,key,"weighted" if m=="dsm_weighted" else m]
                assert int(old["n"])==int(r["n"])
                assert math.isclose(float(old["rmse"]),float(r["rms"]),abs_tol=1.e-7)
        else:
            fields.setdefault(k,[]).append(r)
    for group in fields.values():
        assert sorted(int(r["model_minutes"]) for r in group)==[-60,-15,0,15,60]
        assert len({r["n"] for r in group})==1
    for r in rows("averages"):
        assert math.isclose(float(r["full"])**2,float(r["last_25h"])**2+
                            float(r["tides"])**2+float(r["cross_term"]),abs_tol=1.e-7)
    for r in rows("area"):
        d = r["day"]
        proof = src["checks"][d]
        if r["regime"]=="all":
            assert int(r["n"])==proof["confirmed"]
        assert proof["valid"]==proof["week1"]+proof["week2"]
        assert 0<float(r["implied_p05"])<=float(r["implied_median"])<=float(r["implied_p95"])
        assert float(r["modeled_median"])>0.
    print(len(fields),"clock sensitivity groups verified with original reference scores.")


if __name__=="__main__":
    verify()
