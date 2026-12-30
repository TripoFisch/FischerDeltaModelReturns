"""Cross-check point partition and estimate seven-launch variation."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "heat216_residence_20261230"))
from audit_networklag import validate_inputs
from thermblocks import contrast as sample
from weather_review import campaign, finish, groups, load


def assess(folder, study, cases):
    controls = {
        k + str(h): (("hold", "damped") if not h else ("hold4", "local4"))
        for h in (0, 4)
        for k in cases
    }
    raw, out = campaign(folder, study, tuple(controls), controls)
    frozen = load(ROOT / "dailyrange.json")
    for d, z in raw["issues"].items():
        m = z["meta"]
        validate_inputs(m, d)
        for s, row in z["scores"].items():
            for h in (0, 4):
                receipt = m[str(h)][s]
                assert receipt["qualified"] and receipt["peers"] >= 3
                assert (
                    m["issue"] - h * 3600 - 14400
                    <= receipt["t"]
                    <= m["issue"] - h * 3600
                )
            for band, v in row.items():
                if not v:
                    continue
                values = dict(zip(raw["methods"], v[1:], strict=True))
                earlier = dict(
                    zip(
                        frozen["methods"],
                        frozen["issues"][d]["scores"][s][band][1:],
                        strict=True,
                    )
                )
                for h in ("0", "4"):
                    assert abs(values["original" + h] - earlier["combined" + h]) < 1e-9
    g = groups(raw)
    for group in ("additional", "earlier"):
        starts = g[group]["all"]["launch"]
        evidence = {}
        for name in (*controls, "original0", "original4"):
            ref = sorted({"hold", "hold4" if name[-1] == "4" else "hold"})
            change = {k: sample([r[name] - r[k] for r in starts.values()]) for k in ref}
            misses = [
                d for d, v in starts.items() if v[name] >= min(v["channel"], v["hold"])
            ]
            evidence[name] = {"fresh_misses": misses, "contrasts": change}
            if name in controls:
                t = out[group]["tests"][name]
                means = g[group]["all"]["mean"]
                t["criteria"].update(
                    harmonic=means[name] < means["original" + name[-1]],
                    fresh=len(misses) <= 2 and means[name] < means["hold"],
                )
                t["passes"] = all(t["criteria"].values())
        out[group]["comparison"] = evidence
    return raw, out


def inspect(folder):
    return assess(folder, "pointbias", ("persist", "offset", "shared", "steady"))[1]


if __name__ == "__main__":
    finish("pointbias", inspect)
