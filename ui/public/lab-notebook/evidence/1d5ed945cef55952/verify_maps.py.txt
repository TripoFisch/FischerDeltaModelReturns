"""Check registration, support, cross-section integrals, geometry and dated labels."""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def close(a,b):
    return math.isclose(float(a),float(b),rel_tol=1.e-11,abs_tol=1.e-10)


def check():
    info = json.loads((HERE/"evidence.json").read_bytes())
    assert info["datum"]["grid"]=="NAVD88"
    coords = rows("coordinates")
    assert len(coords)==6
    for row in coords:
        item = info["catalog"][row["code"]]
        assert item["vertical"]=="NAVD88"
        assert str(item["legacy_site"])=="USGS-"+("11447850" if row["code"]=="SSS" else "11447830")
        f = float(row["line_fraction"])
        assert 0.<f<1. and 0.<float(row["photo_fraction"])<1.
        assert close(f*item["line_m"],row["from_start_m"])
        assert close((1.-f)*item["line_m"],row["from_end_m"])
        assert close((f-.5)*item["line_m"],row["midpoint_shift_m"])
        assert close((f-.5)*item["model_m"],row["numerical_shift_m"])
        assert close(f*item["segments"],float(row["segment"])+float(row["within_segment"]))
        assert float(row["nearest_other_m"])>float(row["off_axis_m"])
    data = rows("normal")
    summary = rows("comparison")
    assert len(summary)==2*5*8
    for p in summary:
        subset = [r for r in data if all(r[k]==p[k] for k in ("site","method","water_m"))]
        cuts = [r for r in subset if r["location"]=="transect"]
        assert len(subset)==len(cuts)+4
        wet = [r for r in cuts if r["status"]=="wet"]
        assert len(wet)==int(p["resolved"]) and len(cuts)==int(p["expected"])
        full = sum(float(r["span_m"]) for r in cuts)
        span = sum(float(r["span_m"]) for r in wet)
        assert close(p["support"],span/full) and close(full,cuts[0]["plan_length_m"])
        current = previous = 0.
        for r in wet:
            for field in ("","model_"):
                a = float(r[field+"area"])
                n = float(r["n"])
                perimeter = float(r[field+"perimeter"])
                predicted = n*n*perimeter**(4./3.)/a**(10./3.)
                assert math.isclose(predicted,float(r[field+"drag"]),rel_tol=1.e-11)
            current += float(r["drag"])*float(r["span_m"])
            previous += float(r["model_drag"])*float(r["span_m"])
        assert close(current/previous,p["shape_ratio"])
        assert close(current/previous*full/float(cuts[0]["model_length_m"]),p["ratio"])
    print("Verified six coordinates and 80 integrated geometry screens.")


if __name__=="__main__":
    check()
