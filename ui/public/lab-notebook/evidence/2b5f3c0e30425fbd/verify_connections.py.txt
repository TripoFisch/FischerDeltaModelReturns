"""Independent guardrails on published spatial summaries without private records."""
import csv
import json
import math
from pathlib import Path

FOLDER = Path(__file__).resolve().parent


def check():
    a = json.loads((FOLDER/"survey.json").read_text())
    with (FOLDER/"sites.csv").open() as f:
        sites = {r["place"]:r for r in csv.DictReader(f)}
    with (FOLDER/"surfaces.csv").open() as f:
        reaches = {int(r["channel"]):r for r in csv.DictReader(f)}
    assert set(reaches)==set(range(390,406))
    assert reaches[401]["up"]=="319" and reaches[399]["up"]=="317"
    assert a["connections"]["317"]==[399] and a["connections"]["319"]==[401]
    assert a["node_coefficients"][0][0]==322 and len(a["node_coefficients"])==1
    assert a["liberty_km2"]==sorted(a["liberty_km2"])
    assert 17.89<a["liberty_km2"][2]<17.91
    assert 3700<a["stair_length_m"]<3800 and sorted(a["visible_widths_m"])[2]==60.
    numbers = [float(sites[v]["fraction"]) for v in ("Shag entry","CDEC","USGS")]
    assert .1<numbers[0]<numbers[1]<numbers[2]<.31
    assert 1163<a["gauge_distance_m"]<1165
    arc = (numbers[2]-numbers[1])*float(sites["USGS"]["axis_length_m"])
    assert math.isclose(arc,a["gauge_distance_m"],rel_tol=.01)
    print("Verified tide area, independent contacts and both published SGG positions.")


if __name__=="__main__":
    check()
