"""Six season-year forecasts with identical daily and event support."""

from unittest.mock import patch

import az_model
import numpy as np
from az_layout import same_copy
from az_score import ZONES, score
from bl_score import gate, observed_episodes
from bl_source import SEASONS, YEARS, calendar

from rc_paths import predict
from rc_source import BL, check, read, save


def sensitivity(dates, valid, pred, truth):
    mask = np.isfinite(truth) & np.isfinite(np.stack(list(pred.values()))).all(0)
    keep = score(truth, pred, dates, mask & valid)
    _, idx = np.unique(dates, return_inverse=True)
    weighted = {}
    for k, v in pred.items():
        station = []
        for i, w in enumerate(np.moveaxis((v - truth) ** 2, 1, 0)):
            m = mask[:, i]
            count = np.bincount(idx[m])
            total = np.bincount(idx[m], weights=w[m])
            station.append(np.mean(total[count > 0] / count[count > 0]))
        weighted[k] = {
            z: np.sqrt(np.mean(np.array(station)[s])) for z, s in ZONES.items()
        }
    return {"clean": keep, "dates": weighted}


def evaluate(y, season):
    f, _met, pred, truth, valid, dates = calendar(y, season, "main")
    paths, log = predict(f)
    for key, v in paths.items():
        corrected = pred["base"].copy()
        corrected[:, 5:8] = v
        np.testing.assert_array_equal(np.isfinite(corrected), np.isfinite(pred["base"]))
        pred[key] = corrected
    support = score(truth, pred, dates)
    events = observed_episodes(y, season, pred, truth, dates)
    tests = gate(support, events)
    stress = sensitivity(dates, valid, pred, truth)
    name = f"{season}-{y}"
    earlier = read("scores-" + name, BL)["scores"]
    for k in ("base", "last", "mean"):
        for lead in ("daily", "last"):
            np.testing.assert_allclose(
                support["scores"][k][lead]["stations"],
                earlier[k][lead]["stations"],
                rtol=0,
                atol=1e-10,
            )
    save("paths-" + name, log)
    save("scores-" + name, support)
    save("events-" + name, events)
    save("stress-" + name, stress)
    print(
        name,
        support["dates"],
        "both",
        [k for k, r in tests.items() if r["both"]],
        flush=True,
    )
    return tests


if __name__ == "__main__":
    check("chosen")
    with patch.object(az_model, "subset", same_copy):
        rows = {f"{s}-{y}": evaluate(y, s) for s in SEASONS for y in YEARS}
    counts = {
        name: {k: sum(d[k][name] for d in rows.values()) for k in rows["spring-2023"]}
        for name in ("temperature", "heat", "both")
    }
    save("results", {"calendars": rows, "counts": counts})
    print("Complete passes", [k for k, n in counts["both"].items() if n == len(rows)])
