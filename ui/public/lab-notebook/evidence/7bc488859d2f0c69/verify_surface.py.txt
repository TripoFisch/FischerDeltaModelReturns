"""Independent partition and equal-level volume checks on the public tables."""
from pathlib import Path
import csv
import json
import math

HERE = Path(__file__).resolve().parent


def volume(z,a,k):
    return math.fsum(.5*(a[i]+a[i+1])*(z[i+1]-z[i]) for i in range(k))


def interp(x,y,h):
    if h==x[-1]:
        return y[-1]
    i = next(i for i in range(len(x)-1) if x[i]<=h<x[i+1])
    return y[i]+(h-x[i])*(y[i+1]-y[i])/(x[i+1]-x[i])


def check():
    data = json.loads((HERE/"partition.json").read_bytes())
    assert data["adequate"] and data["invalid_inside"]==0
    assert abs(data["center_km2"]-data["interior_km2"])<.01
    old,area = data["native_table"]
    with (HERE/"footprints.csv").open() as f:
        rows = list(csv.DictReader(f))
    levels = sorted(set(float(r["tide_m"]) for r in rows))
    assert len(rows)==90 and len(levels)==5
    for case in ("central","trim","expand"):
        for k in (4,8):
            for method in ("third","depth","distance"):
                group = [r for r in rows if r["footprint"]==case and int(r["neighbors"])==k
                         and r["method"]==method]
                assert [float(r["tide_m"]) for r in group]==levels
                previous = 0
                for r in group:
                    wet = int(r["connected"])
                    assert wet+int(r["isolated"])==int(r["cells"])
                    assert wet-previous==int(r["newly_wet"])
                    assert min(int(r[key]) for key in ("north_contacts","lower_contacts"))>0
                    assert 0.<=float(r["fraction"])<=1. and 0.<=float(r["increment"])<=1.
                    previous = wet
                if case!="central" or k!=4:
                    continue
                curves = data["curves"][method]
                z,north = curves["north"]
                same,south = curves["south"]
                assert curves["accepted"] and z==same==sorted(set(old+levels))
                expected = [interp(old,area,h) for h in z]
                for i,h in enumerate(z):
                    assert min(north[i],south[i])>0.
                    assert math.isclose(north[i]+south[i],expected[i],rel_tol=1.e-13)
                    prior = north[i-1] if i else 0.
                    difference = expected[i]-(expected[i-1] if i else 0.)
                    item = next((r for r in group if float(r["tide_m"])>=h),group[-1])
                    part = float(item["increment"])
                    assert math.isclose(north[i]-prior,difference*part,abs_tol=1.e-8)
                    assert south[i]>=(south[i-1] if i else 0.) and north[i]>=prior
                    if h in old:
                        baseline = volume(old,area,old.index(h))
                        trial = volume(z,north,i)+volume(z,south,i)
                        assert math.isclose(baseline,trial,rel_tol=1.e-12)
    print("Checked 90 partitions and cumulative storage at all original levels.")


if __name__=="__main__":
    check()
