"""How much of a bottle-versus-gauge disagreement can the neighboring clock explain?"""

import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import field
import numpy as np
import score
from grain_audit import receipts, samples, verified

MINUTE = timedelta(minutes=1)


def convert(raw, t, site, relation):
    code, unit = field.CDEC[site]
    cells = defaultdict(list)
    for r in raw:
        if (r["stationId"], r["SENSOR_NUM"], r["durCode"], r["units"].strip()) != (
            site,
            code,
            "E",
            unit,
        ):
            raise ValueError("Source mismatch")
        date = datetime.strptime(r["date"], "%Y-%m-%d %H:%M") + 8 * field.HOUR
        cells[date.replace(tzinfo=field.UTC)].append(r)
    a, b = relation
    y = np.full(9, np.nan)
    for i in range(-4, 5):
        obs = cells[t + 15 * i * MINUTE]
        if len(obs) != 1:
            continue
        r = obs[0]
        v = r["value"] or 0.0
        if not (r.get("dataFlag") or "").strip() and 0 < v <= 4000:
            y[4 + i] = 10 ** (a * np.log10(v) + b)
    return y


def align(web):
    manifest = receipts()
    rules = score.fixed_rules()
    results = defaultdict(list)
    for sample in samples():
        if not sample["cdec"]:
            continue
        t = datetime.fromisoformat(sample["time"])
        day = (t - 8 * field.HOUR).date()
        site = field.SITES[sample["site"]]
        name = f"read-{site}-{day}.json"
        raw = field.read_json(verified(web / name, manifest[name]["sha256"]))
        if sample["unit"] != field.CDEC[site][1] or sample["level"] != "upper":
            raise ValueError("Wrong station or support")
        y = convert(raw, t, site, rules[site])
        a, b = rules[site]
        expect = 10 ** (a * np.log10(float(sample["cdec"])) + b)
        if not np.isclose(y[4], expect, rtol=1.0e-13, atol=0.0):
            raise ValueError("Exact optical record changed")
        result = {
            "estimate": y,
            "day": day,
            "method": sample["method"],
            "season": "warm" if 5 <= day.month <= 10 else "cool",
            "level": float(sample["ssc"]),
        }
        results[site].append(result)
    if sum(map(len, results.values())) != 184 or set(results) != set(field.CDEC):
        raise ValueError("Panel changed")
    for rows in results.values():
        if len(rows) != len({r["day"] for r in rows}):
            raise ValueError("Duplicate local day")
    return results


def metrics(x):
    return {"mae": np.mean(abs(x)), "rmse": np.sqrt(np.mean(x * x)), "bias": np.mean(x)}


def stress(ref, test):
    n = len(ref)
    strict = False
    omit = None
    if n >= 2:
        total = abs(test) - abs(ref)
        square = test**2 - ref**2
        omit = [
            (total.sum() - total.min()) / (n - 1),
            (square.sum() - square.min()) / (n - 1),
        ]
        strict = bool(n >= 10 and max(omit) < 0)
    return {
        "n": n,
        "exact": metrics(ref),
        "alternative": metrics(test),
        "closer": int((abs(test) < abs(ref)).sum()),
        "ties": int((abs(test) == abs(ref)).sum()),
        "max_delta_mae_mse_omit_one": omit,
        "both_improve_any_omission": strict,
    }


def compare(rows):
    x = np.stack([r["estimate"] for r in rows])
    y = np.array([r["level"] for r in rows])
    if not np.all(np.isfinite(y + x[:, 4])):
        raise ValueError("Missing pair")
    e = x[:, 4] - y
    out = {"n": len(rows), "exact": metrics(e), "windows": {}}
    for j in (1, 2, 4):
        z = x[:, 4 - j : 5 + j]
        valid = np.all(np.isfinite(z), axis=1)
        n = int(valid.sum())
        s = {"complete": n, "missing": len(rows) - n}
        out["windows"][str(15 * j)] = s
        if not n:
            continue
        lo = z[valid].min(axis=1)
        hi = z[valid].max(axis=1)
        residual = np.clip(y[valid], lo, hi) - y[valid]
        if np.max(abs(residual) - abs(e[valid])) > 1.0e-12:
            raise ValueError("Envelope excludes exact value")
        s["bounded"] = stress(e[valid], residual)
        s["bounds_span_mg_L"] = np.percentile(hi - lo, [25, 50, 75]).tolist()
        s["within"] = int((residual == 0).sum())
        s["residual_fraction"] = (
            np.mean(abs(residual)) / np.mean(abs(e[valid]))
            if np.any(e[valid])
            else None
        )
    for key, sl in (("trailing", slice(0, 5)), ("centered", slice(2, 7))):
        valid = np.all(np.isfinite(x[:, sl]), axis=1)
        if not valid.any():
            out[key] = {"n": 0, "both_improve_any_omission": False}
            continue
        z = np.median(x[valid, sl], axis=1)
        out[key] = stress(e[valid], z - y[valid])
    return out


def grade(web):
    records = align(web)
    sites = {}
    for site, rows in records.items():
        sites[site] = {"unit": field.CDEC[site][1], "all": compare(rows)}
        for key in ("season", "method"):
            sites[site][key] = {
                v: compare([r for r in rows if r[key] == v])
                for v in sorted({r[key] for r in rows})
            }
    nearby = [d["all"]["windows"]["15"] for d in sites.values()]
    report = {
        "sites": sites,
        "clock_explains_most": all(
            r["complete"] >= 10
            and r["residual_fraction"] is not None
            and r["residual_fraction"] < 0.5
            for r in nearby
        ),
    }
    for key in ("centered", "trailing"):
        report[key + "_universal"] = all(
            d["all"][key]["both_improve_any_omission"] for d in sites.values()
        )
    return report


if __name__ == "__main__":
    result = grade(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:
        f.write(json.dumps(result, allow_nan=False, indent=2) + "\n")
    for name, site in result["sites"].items():
        z = site["all"]
        print(
            name,
            z["n"],
            z["exact"],
            [
                (d, t["complete"], t.get("within"), t.get("residual_fraction"))
                for d, t in z["windows"].items()
            ],
        )
        for key in ("trailing", "centered"):
            print(key, z[key].get("alternative"))
    print({k: v for k, v in result.items() if k != "sites"})
