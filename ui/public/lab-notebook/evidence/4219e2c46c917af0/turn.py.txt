"""Exploratory change-point hypothesis using the two earlier estimated derivatives."""

import numpy as np

from frozen import guard, history, load_base
from launches import DEV, TRACE, content, read, save
from transition import transition


def select(t, y, target, base, eligible):
    fields, metadata = transition(t, y, target, base, eligible)
    k25 = np.zeros(43, bool)
    k50 = k25.copy()
    interior = k25.copy()
    robust = k25.copy()
    active = k25.copy()
    record = {}
    for entry in metadata.values():
        j = entry["index"]
        active[j] = True
        interior[j] = entry["inside"]
        a = entry["original"]
        daily = entry["daily"]
        weekly = entry["weekly"]
        k25[j] = daily * weekly < 0 and daily * a < 0
        threshold = max(5.0, 0.03 * np.nanmean(y[-100:, j]))
        robust[j] = (
            k25[j] and min(abs(daily), abs(weekly) * 7.0 * 24.0 / 25.0) > threshold
        )
        delta = None
        if all(np.isfinite(v).sum() >= 150 for v in [y[-200:, j], y[-400:-200, j]]):
            delta = float(np.nanmean(y[-200:, j]) - np.nanmean(y[-400:-200, j]))
            k50[j] = delta * weekly < 0 and delta * a < 0
        record[str(j)] = {
            "daily": daily,
            "twoday": delta,
            "weekly": weekly,
            "threshold": threshold,
        }
    candidates = {
        "turn": k25,
        "robust": robust,
        "wide": k50,
        "both": k25 & k50,
        "disagree": k25 ^ k50,
        "reverse": active & ~k25,
        "interior": k25 & interior,
    }
    out = {
        tag: np.where(mask, fields["end"], fields["product"])
        for tag, mask in candidates.items()
    }
    out["product"] = fields["product"]
    chosen = {tag: np.flatnonzero(mask).tolist() for tag, mask in candidates.items()}
    return out, {"measured": record, "chosen": chosen}


def main():
    archive = read("launches.json")
    guard("turn", archive)
    keys = read("meter.json")
    result = {}
    for c in DEV:
        row = archive["receipts"][c]
        t, y, target = history(c, row, 0)
        eligible = keys["cases"][c]["nominal"]["metadata"]["eligible"]
        result[c] = {}
        for name, factor in [("usual", 1.0), ("low", 0.97), ("high", 1.03)]:
            arms, report = select(t, y * factor, target, load_base(c, row), eligible)
            if factor == 1.0:
                with np.load(TRACE / ("transition-" + c + ".npz")) as z:
                    np.testing.assert_allclose(
                        arms["product"], z["product"], atol=1.0e-6
                    )
            np.savez(TRACE / ("turn-" + c + "-" + name + ".npz"), **arms)
            result[c][name] = {
                "checks": report,
                "source": row["train"],
                "predictions": content(arms),
            }
    save("turn", result)


if __name__ == "__main__":
    main()
