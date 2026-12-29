"""Keep daily, distinct dates and overlapping launches separate."""

import numpy as np
from rr_metrics import groups, scores
from source_hours import DAY, stamp

from rs_data import KEYS, sample
from rs_model import predict

LEADS = ("all", "day14")


def aggregate(s):
    # Equal station weight after scoring paired opportunities at each station.
    out = {}
    for lead in LEADS:
        child = [s[k][lead] for k in KEYS[2:]]
        if not all(v["n"] for v in child):
            continue
        out[lead] = {
            k: np.sqrt(np.mean([v["scores"][k]["rmse"] ** 2 for v in child]))
            for k in child[0]["scores"]
        }
    return out


def summary(y, x, z, p, c):
    day = stamp(f"{y}-09-01")
    span = (x["start"] <= day) & (x["start"] + DAY * 14 > day)
    assert span.sum() == 14
    full = groups(96)["full"]
    splits = {
        "full": full,
        "spaced": groups(96)["spaced"],
        "september": np.flatnonzero(span),
        "omit": np.flatnonzero(~span),
    }
    s = {g: {k: scores(z[k], p[k], idx) for k in KEYS} for g, idx in splits.items()}
    s["clean"] = {k: scores(z[k], p[k], full, True) for k in KEYS}
    s["physical"] = {
        k: scores(z[k], p[k], np.flatnonzero(c[k]["admission"])) for k in KEYS
    }
    return {"station": s, "lower": {g: aggregate(v) for g, v in s.items()}}


def stress(y, data, choice):
    out = {}
    for mode in ("civil", "embargo"):
        x, z, s = sample(y, data, mode)
        p, c = predict(y, x)
        keep = {
            k: {key: pred[key] for key in ("mean", "last", "step", choice[k])}
            for k, pred in p.items()
        }
        v = {k: scores(z[k], keep[k], groups(96)["full"]) for k in KEYS}
        out[mode] = {"station": v, "lower": aggregate(v), "support": s, "coverage": c}
    return out


def checks(s, c, a, b, choice):
    out = {}
    for k, key in choice.items():
        site = s["station"]["full"][k]
        row = {"enough_starts": c[k]["physical"] >= 0.8 * 96}
        for lead in LEADS:
            z = site[lead]
            row[lead] = {"coverage": z["n"] >= 0.8 * 96 * (14 if lead == "all" else 1)}
            controls = ["mean", "last", "step"]
            if k in KEYS[:2]:
                controls += ["target", "objective"]
            for m in controls:
                row[lead][m] = z["scores"][key]["rmse"] < z["scores"][m]["rmse"]
            row[lead]["no_damage"] = (
                z["scores"][key]["rmse"] <= z["scores"]["mean"]["rmse"] + 0.05
            )
            i = b[k][key][lead]
            row[lead]["interval"] = (
                0.75 <= i["coverage"] <= 0.85
                and i["interval_score"] < b[k]["mean"][lead]["interval_score"]
            )
        out[k] = row
    q = a["raw"]["scores"]
    out["events"] = {
        v: q["three"]["hours"][v] <= q["mean"]["hours"][v] for v in ("miss", "false")
    }
    return out
