"""External transfer test of frozen Sacramento sampling bands at USGS 11303500."""

import json
import sys
from collections import Counter
from pathlib import Path

from grain_audit import delays, numerical, verified
from river_sites import VERNALIS, emit, inventory, station
from spread_score import evaluate, order, select
from visit_spread import SINGLE, collect

TRAINING = "484b1675e14ade0eb1172c9550af7f6bfb2dceb1312eaa7cc08d603bd0b62a47"
MODEL = (
    Path(__file__).resolve().parents[1]
    / "ssc216_freeport_scale_20261230"
    / "scales.json"
)


def matching(r):
    if r["Location_Identifier"] != VERNALIS:
        return False
    _, name, lat, lon = station(r)
    if name != "SAN JOAQUIN R NR VERNALIS CA" or not (
        37.67 < lat < 37.68 and -121.27 < lon < -121.26
    ):
        raise ValueError("Conflicting site description")
    return True


def transfer(rows, prior):
    cutoff = prior["cutoff_mg_L"]
    groups = {
        "all": rows,
        "low": [r for r in rows if r[1][0] <= cutoff],
        "high": [r for r in rows if r[1][0] > cutoff],
    }
    scores = {
        name: {key: evaluate(data, scaled) for key, scaled in prior["training"].items()}
        for name, data in groups.items()
    }
    guards = {}
    fixed = scores["all"]["fixed"]
    for name in ("particle", "relative"):
        candidate = scores["all"][name]
        checks = {
            "support": len(rows) >= 30
            and min(len(groups[g]) for g in ("high", "low")) >= 10,
            "coverage": bool(rows) and 0.85 <= candidate["joint_coverage"] <= 1.0,
            "score": bool(rows)
            and candidate["interval_score"] < fixed["interval_score"],
            "mae": bool(rows) and candidate["mae"] < fixed["mae"],
            "groups": all(
                groups[g]
                and scores[g][name]["interval_score"]
                <= scores[g]["fixed"]["interval_score"]
                for g in ("high", "low")
            ),
        }
        guards[name] = {"checks": checks, "all": all(checks.values())}
    return {
        "groups": scores,
        "guards": guards,
        "cutoff_mg_L": cutoff,
        "first_last_date": [rows[0][0], rows[-1][0]] if rows else None,
        "order_check": order(rows),
    }


def test_intervals(rows, model):
    out = {}
    for name in ("forward", "reverse_within_visit"):
        prior = model[name]
        v = rows if name == "forward" else [(d, t[::-1]) for d, t in rows]
        later = [r for r in v if r[0] > prior["training_end"]]
        out[name] = {"all": transfer(v, prior), "later": transfer(later, prior)}
    return {
        "results": out,
        "passes": {
            law: all(
                r["guards"][law]["all"]
                for section in out.values()
                for r in section.values()
            )
            for law in ("particle", "relative")
        },
    }


def report(web):
    model = json.loads(verified(MODEL, TRAINING).read_bytes())
    src, rows = inventory(web)
    if src != model["source"]:
        raise ValueError("Response mismatch")
    sub = [r for r in rows if matching(r)]
    all_methods, omit, limits = collect(sub)
    dates = all_methods.get(SINGLE, {})
    triples, misses = select(dates)
    lag = [delays(r["Activity_StartDate"], r["LabInfo_AnalysisStartDate"]) for r in sub]
    return {
        "location": VERNALIS,
        "source": src,
        "frozen_sha256": TRAINING,
        "all_records": len(sub),
        "status": Counter(r["Result_MeasureStatusIdentifier"] for r in sub),
        "methods": Counter(r["SampleCollectionMethod_Name"] for r in sub),
        "all_equipment": Counter(
            r["SampleCollectionMethod_EquipmentName"] for r in sub
        ),
        "single_equipment": Counter(
            r["SampleCollectionMethod_EquipmentName"]
            for r in sub
            if r["SampleCollectionMethod_Name"] == SINGLE
        ),
        "analysis_days": numerical([d for d in lag if d is not None]),
        "delay_above_90": sum(d > 90 for d in lag if d is not None),
        "rejections": omit,
        "reporting_limit_mg_L": limits,
        "accepted_methods": {
            m: sum(map(len, g.values())) for m, g in all_methods.items()
        },
        "single_days": len(dates),
        "triplets": len(triples),
        "misses": misses,
        **test_intervals(triples, model),
    }


if __name__ == "__main__":
    data = report(Path(sys.argv[1]))
    emit(data, Path(sys.argv[2]))
    print({k: v for k, v in data.items() if k not in ("results", "source")})
    for name, d in data["results"].items():
        for sub, z in d.items():
            print(name, sub, z["guards"])
            for group, g in z["groups"].items():
                print(
                    group,
                    g["fixed"]["n"],
                    {
                        mode: [
                            round(r[k], 3)
                            for k in (
                                "joint_coverage",
                                "mean_width",
                                "mae",
                                "interval_score",
                            )
                            if k in r
                        ]
                        for mode, r in g.items()
                    },
                )
