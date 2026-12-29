"""Empirical analogue probabilities at the upper riffle. Fixed physical screens."""

import sys
from datetime import UTC, datetime

import numpy as np
from source_hours import stamp

from analogue_feather import LEAD, closest, features
from assess_feather import SPLIT, years
from feather_data import launch
from feather_inputs import DAY, read, save
from merge_feather import merged
from skill_feather import event

SCREENS = (17.5, 20.5)


def empirical(samples, weight):
    order = np.argsort(samples, axis=0)
    cumulative = np.cumsum(weight[order], axis=0)
    ids = np.arange(14)
    low, high = (
        samples[order[(cumulative >= q).argmax(0), ids], ids] for q in (0.1, 0.9)
    )
    return np.stack([low, high, *[weight @ (samples > c) for c in SCREENS]], axis=-1)


def ensemble(x, case, q):
    states = features(x["days"][:, -7:, [3, 4, 6, 1]])
    n = len(states)
    out = {}
    counts = []
    for i, t in enumerate(x["start"]):
        year = datetime.fromtimestamp(int(t), UTC).year
        d = (t - stamp(f"{year}-05-13")) // DAY
        sample = closest(d, states[i], case == "civil", "hydro", 21)
        if sample is None or not x["ready"][i, 3]:
            counts.append(0)
            continue
        records, initial, notes = sample
        counts.append(len(records))
        for size in (5, 21):
            f = records[:size, :, 0]
            offset = x["days"][i, -1, 3] - initial[:size, 0, None]
            distance = np.array(notes["distance"][:size])
            ways = {
                "level": f,
                "change": f + offset,
                "fade": f + offset * np.exp(-LEAD / 7),
                "recenter": f - f.mean(0) + q[i],
            }
            for kind, w in (
                ("equal", np.ones(len(f))),
                ("weighted", 1 / (1 + distance**2)),
            ):
                for key, p in ways.items():
                    name = f"{key}_{kind}_{size}"
                    values = out.setdefault(name, np.full((n, 14, 4), np.nan))
                    values[i] = empirical(p, w / w.sum())
    return out, counts


def reliability(target, rates):
    boundaries = np.minimum(4, np.floor(5 * rates)).astype(int)
    out = []
    for i in range(5):
        ok = boundaries == i
        out.append(
            [int(ok.sum()), float(rates[ok].mean()), float(target[ok].mean())]
            if ok.any()
            else [0, None, None]
        )
    return out


def summary(truth, v, baseline, hold):
    valid = (
        np.isfinite(truth)
        & np.isfinite(v).all(-1)
        & np.isfinite(baseline)
        & np.isfinite(hold)
    )
    if not valid.any():
        return None
    goal = truth[valid]
    a, b = v[..., 0][valid], v[..., 1][valid]
    out = {
        "n": int(valid.sum()),
        "covered": np.mean((goal >= a) & (goal <= b)),
        "width": np.mean(b - a),
        "score": np.mean(
            b - a + 10 * np.maximum(0, a - goal) + 10 * np.maximum(0, goal - b)
        ),
    }
    for j, c in enumerate(SCREENS):
        actual = goal > c
        prob = v[..., j + 2][valid]
        point = (baseline[valid] > c).astype(float)
        steady = (hold[valid] > c).astype(float)
        mask = np.ones(len(goal), bool)
        out[str(c)] = {
            "brier": np.mean((prob - actual) ** 2),
            "point": np.mean((point - actual) ** 2),
            "hold": np.mean((steady - actual) ** 2),
            "events": event(prob >= 0.5, actual, mask),
            "base": event(point > 0, actual, mask),
            "sharpness": np.std(prob),
            "bins": reliability(actual, prob),
        }
    return out


def compute(y, case):
    x, z = launch(y, case)
    baseline = merged(x, case)[0][:, :, 3]
    hold = np.broadcast_to(x["days"][:, -1, 3, None], baseline.shape)
    values, counts = ensemble(x, case, baseline)
    return z["daily"][:, :, 3], baseline, hold, values, counts


def results(truth, baseline, hold, values):
    report = {}
    for method, v in values.items():
        rows = {
            g: summary(truth[ix], v[ix], baseline[ix], hold[ix])
            for g, ix in SPLIT.items()
        }
        for key, j in (("all", 0), ("week2", 7), ("day14", 13)):
            rows[key] = summary(truth[:, j:], v[:, j:], baseline[:, j:], hold[:, j:])
        report[method] = rows
    return report


def run(y):
    goal, q, h, values, counts = compute(y, "main")
    report = results(goal, q, h, values)
    if y == 2023:
        picked = min(report, key=lambda m: report[m]["all"]["17.5"]["brier"])
        save("tail-choice", {"method": picked, "tested": len(report)})
    selected = read("tail-choice")["method"]
    stress = {}
    for key in ("warm", "cold", "embargo", "civil"):
        g, b, u, options, _ = compute(y, key)
        stress[key] = results(g, b, u, {selected: options[selected]})[selected]
    for label, eps in (("verify_plus", 0.3), ("verify_minus", -0.3)):
        stress[label] = results(goal + eps, q, h, {selected: values[selected]})[
            selected
        ]
    save("tails-" + str(y), {"main": report, "support": counts, "variants": stress})
    print(y, selected, report[selected]["all"])


if __name__ == "__main__":
    for y in years(sys.argv[1]):
        run(y)
