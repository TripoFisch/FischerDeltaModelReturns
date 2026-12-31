"""Recalculate all footprint and tidal volume comparisons from aggregate evidence."""
import csv
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXISTING = HERE.parent/"liberty_surface_20261231"


def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def volume(x,z):
    return sum((x[k]+x[k+1])*(z[k+1]-z[k])*.5 for k in range(len(z)-1))


def check():
    inventory = json.loads((HERE/"inventory.json").read_bytes())
    current = rows(HERE/"connected.csv")
    former = rows(EXISTING/"footprints.csv")
    samples = rows(HERE/"surface.csv")
    z = [float(r["tide_m"]) for r in samples]
    assert len(current)==30 and len(z)==5 and sorted(z)==z
    assert len(inventory["estimates"])==18 and inventory["nodata"]==0
    for r in current:
        u,v,uv = (int(r[k]) for k in ("north_m2","south_m2","common_m2"))
        total = int(r["connected_m2"])
        assert total==u+v-uv==int(r["excluded_m2"])+int(r["clean_m2"])
        assert total<=int(r["wet_m2"]) and uv<=min(u,v)
    coverage = set()
    for record in inventory["estimates"]:
        case,k,method = (record[f] for f in ("case","neighbors","method"))
        coverage.add((case,k,method))
        old = [r for r in former if r["footprint"]==case and r["method"]=="third" and int(r["neighbors"])==k]
        new = [r for r in current if r["case"]==case and int(r["neighbors"])==k]
        assert [float(r["tide_m"]) for r in old]==[float(r["tide_m"]) for r in new]==z
        assert record["liberty"]==[int(r["connected"])*100 for r in old]
        assert record["holland"]==[int(r[method]) for r in new]
        before = [a-b for a,b in zip(record["native"],record["liberty"],strict=True)]
        after = [a-b for a,b in zip(before,record["holland"],strict=True)]
        assert before==record["before_m2"] and after==record["after_m2"]
        for err,term in ((before,"old"),(after,"new")):
            assert math.isclose(volume(err,z),record[term+"_volume_error_m3"])
        changes = [abs(a)<abs(b) for a,b in zip(after,before,strict=True)]
        assert sum(changes)==record["levels_better"] and changes[2]==record["mtl_better"]
        passed = abs(volume(after,z))<abs(volume(before,z)) and sum(changes)>=3
        assert record["supported"]==(passed and record["mtl_path"] and changes[2])
    assert len(coverage)==18
    print("Verified 18 footprint comparisons over 5 tide levels, including accessibility and volume.")


if __name__=="__main__":
    check()
