"""Independent weekly score, local comparison and nonoverlapping date checks."""

import numpy as np
from weekly_exposure import ROOT, YEARS, put, BANDS, inside, DAY
from weather_reproduce import read

ARMS = ("pooled", "local", "mixed", "signed")
PROB = ("reference", "weather", "independent", *ARMS)


def empirical(b):
    return np.bincount(b.sum(1), minlength=8) / len(b)


def alternative(row):
    mass = np.asarray(row)
    assert np.allclose(mass.sum(1), 1.0)
    days = np.arange(8)
    lower = np.argmax(np.cumsum(mass, axis=1) >= 0.5 - 1e-12, axis=1)
    upper = 7 - np.argmax(np.cumsum(mass[:, ::-1], axis=1) >= 0.5 - 1e-12, axis=1)
    modal = mass >= mass.max(axis=1, keepdims=True) - 1e-12
    return dict(
        mean=mass @ days,
        median=0.5 * (lower + upper),
        mode=(modal @ days) / modal.sum(1),
    )


def duration(pred, truth):
    diff = pred - truth
    return dict(n=len(diff), mae=abs(diff).mean(), rmse=np.sqrt(np.mean(diff**2)))


def audit(p, truth):
    assert min(p) > -1.0e-12 and max(p) < 1.0 + 1.0e-12
    p = np.clip(p, 0.0, 1.0)
    label = np.minimum(9, (10.0 * p + 1.0e-10).astype(int))
    table = {}
    for i in np.unique(label):
        use = label == i
        table[str(i)] = dict(
            n=int(use.sum()), mean=p[use].mean(), actual=truth[use].mean()
        )
    return dict(n=len(p), brier=np.mean((p - truth) ** 2), bins=table)


def study(t, span, values, actual, a, b, storage):
    valid = np.isfinite(actual).all(2) & np.isfinite(values).all((2, 3))
    error = actual - values[..., 1]
    base = inside(values, a, b).sum(2)
    days = inside(actual, a, b).sum(2)
    output = []
    for i, j in zip(*np.where(valid), strict=True):
        offset = i % 14
        storage["all"][offset].append((days[i, j], *base[i, j]))
        end = t + span * DAY
        ok = valid & (end[:, None] >= t[i] - 56 * DAY) & (end[:, None] < t[i])
        if ok[:, j].sum() < 20 or ok.sum() < 60:
            continue
        pooled = error[ok]
        local = error[ok[:, j], j]
        signed = values[i, j, :, 1]
        r = inside(signed + np.vstack((pooled, -pooled)), a, b)
        p = empirical(r)
        s = empirical(inside(signed + np.vstack((local, -local)), a, b))
        q = empirical(inside(signed + pooled, a, b))
        probs = [
            (days[ok[:, j], j] < 7).mean(),
            float(base[i, j, 1] < 7),
            1.0 - r.mean(0).prod(),
        ]
        count = np.array([p, s, (p + s) / 2, q])
        probs.extend(1.0 - count[:, 7])
        output.append((days[i, j], base[i, j, 1], count, probs))
        storage["paired"][offset].append((float(days[i, j] < 7), *probs))
    n, weather, array, prob = [np.asarray(c) for c in zip(*output, strict=True)]
    test = {key: audit(x, n < 7) for key, x in zip(PROB, prob.T, strict=True)}
    lengths = {}
    for k, m in enumerate(ARMS):
        lengths[m] = {
            key: duration(v, n) for key, v in alternative(array[:, k]).items()
        }
    return dict(n=len(n), baseline=duration(weather, n), length=lengths, prob=test)


def periods(storage):
    blocks = []
    for raw, paired in zip(storage["all"], storage["paired"], strict=True):
        assert raw and paired
        n, a, b = np.array(raw).T
        v, *pred = np.array(paired).T
        blocks.append(
            dict(
                n=len(n),
                supported=len(v),
                seasonal=duration(a, n),
                weather=duration(b, n),
                scores={
                    k: np.mean((v - p) ** 2) for k, p in zip(PROB, pred, strict=True)
                },
            )
        )
    return blocks


def main():
    saved = read("weekly-exposure.json")
    output = {}
    storage = {
        f: {k: [[] for _ in range(14)] for k in ("all", "paired")} for f in BANDS
    }
    for y in YEARS:
        with np.load(ROOT / f"heat-air-{y}.npz") as z:
            for region in ("rivers", "interior"):
                for w in (1, 2):
                    key = f"{y}-{region}-{w}"
                    old = saved[key]
                    ids = [list(z["names"]).index(s) for s in old["sites"]]
                    span = 7 * w
                    values = z["forecast"][0][:, ids, span - 7 : span]
                    days = z["truth"][:, ids, span - 7 : span]
                    for f, (a, b) in BANDS.items():
                        row = study(z["times"], span, values, days, a, b, storage[f])
                        assert row["n"] == old["supported"]
                        for k, v in old["paired"][f]["results"].items():
                            assert abs(row["prob"][k]["brier"] - v["brier"]) < 1.0e-10
                            if k in ARMS:
                                assert (
                                    abs(v["mae"] - row["length"][k]["mean"]["mae"])
                                    < 1e-10
                                )
                        output[key + "-" + f] = row
    summary = {s: periods(d) for s, d in storage.items()}
    put("weekly-decisions.json", dict(comparisons=output, offsets=summary))
    for s, arr in summary.items():
        print(
            s,
            "counts",
            sum(t["weather"]["mae"] < t["seasonal"]["mae"] for t in arr),
            "probabilities",
            *[
                sum(t["scores"]["pooled"] < t["scores"][k] for t in arr)
                for k in ("weather", "independent", "reference")
            ],
        )
    for k in ARMS:
        print(
            k,
            [
                sum(
                    all(
                        z["length"][k][m][v] <= z["baseline"][v]
                        for v in ("mae", "rmse")
                    )
                    for z in output.values()
                )
                for m in ("mean", "median", "mode")
            ],
        )
    for k in PROB:
        print(
            k,
            sum(
                z["prob"][k]["brier"] < z["prob"]["reference"]["brier"]
                for z in output.values()
            ),
        )


if __name__ == "__main__":
    main()
