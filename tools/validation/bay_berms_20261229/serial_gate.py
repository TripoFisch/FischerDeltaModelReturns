"""Does measuring dissipative losses in series avoid a free amplitude?"""

from pathlib import Path

import numpy as np

import flap
from read_gate_plot import lock, read, write

SCALES = flap.COEFF
X = SCALES[None, :, None]
Y = SCALES[None, None, :]
ALTERNATIVES = ("series", "opening", "product")
POLICY = ("calibrated", "both", *ALTERNATIVES)
GAPS = (0, 3)


def shapes(head, gap):
    base = flap.compiled(head, gap, 1.0)[:, None, None]
    h = head[:, None, None]
    assert min(head) > 0.0
    # No uncontrolled opening multiplier. Dissipative head losses in
    # series avoid the cross term in the earlier product law.
    series = base / np.sqrt(1.0 + (X / h) ** 2 + h / Y)
    remain = np.maximum(0.0, h - X)
    opening = base * np.sqrt((remain / h) / (1.0 + remain / Y))
    product = base * h / np.hypot(h, X) / np.sqrt(1.0 + h / Y)
    return {"series": series, "opening": opening, "product": product}


def verify():
    x = np.linspace(0.001, 3.48, 65)
    worst = 0.0
    for gap in GAPS:
        allowed = flap.compiled(x, gap, 1.0)
        for curve in shapes(x, gap).values():
            assert min(np.diff(curve, axis=0).ravel()) >= -1.0e-14
            assert min(curve.ravel()) >= 0.0
            excess = max((curve - allowed[:, None, None]).ravel())
            worst = max(worst, excess)
            assert excess <= 1.0e-12
    return {
        "positive_head_checks": len(x),
        "curves_per_law_per_gap": len(SCALES) ** 2,
        "max_excess_cfs": worst,
    }


def estimate(h, y, bins, gap):
    src = shapes(h, gap)
    base = flap.compiled(h, gap, 1.0)
    predictions = {k: np.full_like(h, np.nan) for k in POLICY}
    rows = []
    for label in np.unique(bins):
        test = bins == label
        train = ~test
        blocks = len(np.unique(bins[train]))
        row = {
            "test": int(test.sum()),
            "train": int(train.sum()),
            "bin": int(label),
            "blocks": blocks,
            "shapes": {},
        }
        if train.sum() >= 10 and blocks >= 4:
            for key, curve in src.items():
                cost = curve[train] - y[train, None, None]
                value = np.einsum("ijk,ijk->jk", cost, cost)
                ij = np.unravel_index(value.argmin(), value.shape)
                predictions[key][test] = curve[test, ij[0], ij[1]]
                row["shapes"][key] = {
                    "scales_ft": [float(SCALES[i]) for i in ij],
                    "at_limit": any(i in (0, len(SCALES) - 1) for i in ij),
                    "fit_minima": int(
                        np.sum(
                            np.isclose(value, value.min(), atol=1.0e-10, rtol=1.0e-12)
                        )
                    ),
                }
            for key, t in (
                ("calibrated", base[:, None]),
                ("both", src["product"].reshape(len(h), -1)),
            ):
                i, a, params = flap.choose(t[train], y[train], key)
                row["shapes"][key] = params
                predictions[key][test] = t[test, i] * a
        rows.append(row)
    return predictions, rows


def phase(gap, prior):
    x, y, _, delta = flap.data()

    def calculate(h, q, key, group="main"):
        pred, folds = estimate(h, q, flap.groups(key, *flap.GROUPS[group]), gap)
        scored = flap.score(key, q, pred)
        return {"matched": scored, "folds": folds}

    normal = {g: calculate(x, y, x, g) for g in flap.GROUPS}
    if not gap:
        for g in normal:
            for band in flap.BANDS:
                for k in ("calibrated", "both"):
                    first = prior["tracks"][g]["matched"][band][k]["rmse"]
                    np.testing.assert_allclose(
                        normal[g]["matched"][band][k]["rmse"],
                        first,
                        rtol=1.0e-10,
                        atol=1.0e-12,
                    )
    shifted = {}
    omit = {}
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            if a or b:
                shifted[f"{a},{b}"] = calculate(x + a * delta[0], y + b * delta[1], x)[
                    "matched"
                ]
    for i in range(len(x)):
        keep = np.arange(len(x)) != i
        omit[str(i)] = calculate(x[keep], y[keep], x[keep])["matched"]
    decisions = {}
    for name in ALTERNATIVES:
        limits = sum(
            1
            for track in normal.values()
            for row in track["folds"]
            if row["shapes"] and row["shapes"][name]["at_limit"]
        )
        ambiguous = sum(
            1
            for track in normal.values()
            for row in track["folds"]
            if row["shapes"] and row["shapes"][name]["fit_minima"] > 1
        )
        effect = {
            g: flap.contrast(t["matched"], name, "calibrated")
            for g, t in normal.items()
        }
        compare = flap.contrast(normal["main"]["matched"], name, "both")
        deltas = flap.summarize(name, "calibrated", shifted)
        influence = flap.summarize(name, "calibrated", omit)
        robust = bool(
            max(effect["main"].values()) <= -0.05
            and max(max(c.values()) for c in effect.values()) < 0.0
            and not limits
            and not ambiguous
            and deltas["passing"]
            and influence["passing"]
        )
        better = bool(max(compare.values()) <= 0.0 and compare["all"] <= -0.05)
        decisions[name] = {
            "blocked": effect,
            "marker": deltas,
            "influence": influence,
            "limits": limits,
            "ties": ambiguous,
            "prior_shape_change": compare,
            "candidate": robust,
            "beats_prior_shape": better,
        }
    return {
        "gap_inches": gap,
        "tracks": normal,
        "shifts": shifted,
        "omissions": omit,
        "decisions": decisions,
    }


def main():
    token = lock("loss")
    assert not Path("losses.json").exists()
    previous = read("pipe")
    assert previous["lock"] == lock("discharge")
    tests = verify()
    records = {str(g): phase(g, previous) for g in GAPS}
    advanced = {}
    for key in ALTERNATIVES:
        checks = [v["decisions"][key] for v in records.values()]
        advanced[key] = {
            "over_constant": all(t["candidate"] for t in checks),
            "over_combined": all(
                t["candidate"] and t["beats_prior_shape"] for t in checks
            ),
        }
    write(
        "losses",
        {"lock": token, "hydraulics": tests, "panels": records, "advance": advanced},
    )
    for g, panel in records.items():
        print(
            g,
            {
                k: round(v["rmse"], 4)
                for k, v in panel["tracks"]["main"]["matched"]["all"].items()
            },
        )
        for k, z in panel["decisions"].items():
            print(k, z["limits"], z["ties"], z["blocked"]["main"])
    print(advanced)


if __name__ == "__main__":
    main()
