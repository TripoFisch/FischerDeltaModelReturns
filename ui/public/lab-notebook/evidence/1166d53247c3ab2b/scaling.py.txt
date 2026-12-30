"""Signed interaction of a fixed replay response with measured residuals."""

import json
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def terms(r):
    old = r["original"] ** 2
    direct = r["daily"] ** 2
    opposite = r["opposite"] ** 2
    interaction = (direct - opposite) * 0.5
    amplitude = (direct + opposite) * 0.5 - old
    assert amplitude >= -1.0e-11
    assert abs(old + interaction + amplitude - direct) < 1.0e-10
    assert abs(old - interaction + amplitude - opposite) < 1.0e-10
    return {"interaction": interaction, "amplitude": max(0.0, amplitude)}


def classify(rows):
    i = mean(r["interaction"] for r in rows)
    a = mean(r["amplitude"] for r in rows)
    if abs(i) < 1.0e-8 or abs(i + a) < 1.0e-8:
        label = "unresolved"
    elif i > 0:
        label = "adverse direction"
    elif i + a > 0:
        label = "excess amplitude"
    else:
        label = "helpful direction"
    return {
        "label": label,
        "interaction": i,
        "amplitude": a,
        "full": i + a,
        "half": i * 0.5 + a * 0.25,
        "quarter": i * 0.25 + a * 0.0625,
    }


def complete(path):
    raw = json.loads((path / "retrospective.json").read_bytes())
    result = {}
    for s in sorted({s for r in raw.values() for s in r["sites"]}):
        result[s] = {}
        for key in ("base", "pair"):
            starts = {d: terms(r["sites"][s][key]) for d, r in raw.items() if s in r["sites"]}
            overall = classify(starts.values())
            omissions = {d: classify([r for day, r in starts.items() if day != d]) for d in starts}
            overall["robust"] = overall["label"] != "unresolved" and all(
                v["label"] == overall["label"] for v in omissions.values()
            )
            result[s][key] = {"overall": overall, "omissions": omissions, "starts": starts}
    return result


if __name__ == "__main__":
    r = complete(HERE)
    if len(sys.argv) == 2:
        (Path(sys.argv[1]) / "sign.json").write_text(json.dumps(r, indent=2, allow_nan=False) + "\n")
    else:
        assert r == json.loads((HERE / "sign.json").read_bytes())
    for site, estimates in r.items():
        for key, x in estimates.items():
            stats = x["overall"]
            print(
                site,
                key,
                stats["label"],
                stats["robust"],
                *(round(stats[k], 6) for k in ("interaction", "amplitude", "full", "half", "quarter")),
            )
