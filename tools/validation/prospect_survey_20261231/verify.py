"""Verify the geometry screening claims without downloading public imagery again."""
from pathlib import Path
from math import dist, isclose
import json


def read(name):
    return json.loads(Path(__file__).with_name(name+".json").read_bytes())


def check():
    first = read("locations")
    independent = read("external")
    assert not first["passed"] and not independent["passed"]
    assert len(first["validated"])==1 and first["validated"][0]>50.
    assert independent["n"]==17 and independent["p90_m"]>25.
    audit = read("mouth")
    assert audit["displacement_from_389_midpoint_m"]>2900.
    upper,lower = (audit["observed"][k] for k in ("north","mouth"))
    assert all(x["unambiguous_by_distance"] and x["channel"]==390 for x in (upper,lower))
    assert not audit["observed"]["south"]["unambiguous_by_distance"]
    for point in (upper,lower):
        assert point["next_distance_m"]-point["distance_m"]>2.*point["radius_m"]
        assert isclose(point["fraction"]*point["length_m"],point["at_m"])
    assert upper["interval"][1] < lower["interval"][0]
    assert lower["interval"][1] < audit["miner"]["fraction"]
    south = audit["observed"]["south"]
    assert dist(south["site"],lower["site"]) < audit["spur_length_m"]
    assert sorted(v["width_m"] for v in audit["visible_widths"]) == [24.,38.,38.,41.,41.]
    print("Failed checks retained, both diagnostic connections precede the Miner gauge.")


if __name__=="__main__":
    check()
