"""Cross-check reported apertures, support, volumes and resistance against transect summaries."""
from pathlib import Path
import csv
import json
import math

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def check():
    geo = json.loads((HERE/"source.json").read_bytes())
    assert geo["corridor_nodata"]==0 and geo["datum"]=="NAVD88"
    cross = rows("transects.csv")
    assert len(cross)==geo["cuts"]
    active = [r for r in cross if r["usable"]=="True" and r["status"]=="resolved"]
    controls = rows("summary.csv")
    assert len(controls)==25 and all(int(r["eligible"])==sum(int(r[k]) for k in
                            ("resolved","beyond","unresolved")) for r in controls)
    mean, = [r for r in controls if r["case"]=="primary" and math.isclose(float(r["tide_m"]),4.22*.3048)]
    assert int(mean["resolved"])==len(active)
    n = float(mean["roughness"])
    area = loss = 0.
    for row in active:
        a,w,p = (float(row[k]) for k in ("area","width","perimeter"))
        assert math.isclose(a/w,float(row["mean_depth"]))
        area += a
        loss += n**2*p**(4./3.)/a**(10./3.)
    assert math.isclose(area/len(active),float(mean["mean_area"]))
    assert math.isclose(loss*geo["length_m"]/len(active),float(mean["mean_resistance"]))
    for r in controls:
        assert math.isclose(float(r["mean_resistance"])/float(r["donor_resistance"]),float(r["drag_ratio"]))
        assert math.isclose(float(r["mean_area"])*geo["length_m"],float(r["representative_m3"]))
    links = rows("connections.csv")
    assert len(links)==10 and all(r["connected"]=="True" for r in links)
    print("Matched 25 geometry readings and 10 connected terrain screens.")


if __name__=="__main__":
    check()
