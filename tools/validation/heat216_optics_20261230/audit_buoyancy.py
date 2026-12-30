"""Calculate conditional temperature-span scores without private day series."""

import hashlib
import json
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def metric(items, kind):
    group = [v["metrics"][kind] for v in items]
    out = {
        "blocks": len(group),
        "over": sum(r["density_range"] > r["reference"] for r in group),
        "contracted": sum(r["contracted"] > r["reference"] for r in group),
    }
    for key in ("hold", "pair", "base"):
        e = [x["estimates"][key] - x["density_range"] for x in group]
        out[key] = {
            "rmse": math.sqrt(mean(x * x for x in e)),
            "bias": mean(e),
            "missed": sum(
                x["estimates"][key] <= x["reference"] < x["density_range"]
                for x in group
            ),
            "false": sum(
                x["estimates"][key] > x["reference"] >= x["density_range"]
                for x in group
            ),
        }
    out["wins"] = out["pair"]["rmse"] < min(out[k]["rmse"] for k in ("hold", "base"))
    return out


def summarize(case):
    source = HERE.parent / "delta_heat_branches_20261230/levels.json"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == case["support"]
    current = case["cases"]
    dates = sorted({x["date"] for x in current})
    labels = sorted({x["station"] for x in current})
    assert len(dates) == 7 and len(labels) == 6
    assert len({(q["date"], q["station"], q["window"]) for q in current}) == len(
        current
    )
    for item in current:
        assert 0 <= item["window"] < 13 and 80 <= item["quarters"] <= 100
        for x in item["metrics"].values():
            assert x["density_range"] >= 0 and x["reference"] > 0
            assert x["estimates"]["hold"] == 0
    output = {}
    for k in ("fresh", "brackish", "middle", "middle_brackish"):
        sites = {
            s: metric([r for r in current if r["station"] == s], k) for s in labels
        }
        omit = {s: metric([r for r in current if r["station"] != s], k) for s in labels}
        starts = {s: metric([r for r in current if r["date"] == s], k) for s in dates}
        total = metric(current, k)
        passed = (
            total["wins"]
            and all(x["wins"] for x in omit.values())
            and sum(x["wins"] for x in sites.values()) >= 4
            and sum(x["wins"] for x in starts.values()) >= 5
        )
        output[k] = {
            "overall": total,
            "stations": sites,
            "omissions": omit,
            "dates": starts,
            "passes": passed,
        }
    return output


if __name__ == "__main__":
    data = json.loads((HERE / "buoyancy.json").read_bytes())
    report = summarize(data)
    assert report == json.loads((HERE / "buoyancy-checks.json").read_bytes())
    print({k: r["passes"] for k, r in report.items()})
