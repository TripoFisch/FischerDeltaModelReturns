"""Lock historic path support, check chronology and assess the two later seasons."""

import sys

import numpy as np
from cp_model import replay

from pb_event import predictions, score
from pb_policy import METHODS, PATHS, forecast, masked, precompute
from pb_ranges import check_reference, evaluate
from pb_source import YEARS, check, save, source


def training():
    check("pre")
    hist = precompute(source(2023))
    complete = np.isfinite(hist["errors"]).all(-1).sum(0)
    assert complete.min() >= 20
    # Shift only a copied synthetic calendar for an initial timing invariant.
    dummy = masked(hist, 55)
    for key in ("launch", "target"):
        dummy[key] += 366 * 86400
    for row in (0, 55, 110):
        first = forecast(hist, dummy, row, 0)
        second = forecast(hist, masked(dummy, row), row, 0)
        np.testing.assert_array_equal(first[0], second[0])
        for k in PATHS:
            np.testing.assert_array_equal(first[1][k], second[1][k])
    save(
        "training",
        {
            "year": 2023,
            "complete": complete,
            "days": len(hist["launch"]),
            "constraints": [
                "lead verification before issue",
                "only complete 2023 paths in trajectory estimates",
                "no station transfer",
            ],
        },
    )


def transfer(y, old):
    raw = source(y)
    current = precompute(raw)
    n, g, _ = current["errors"].shape
    bands = np.full((n, g, len(METHODS), 3, 3), np.nan)
    trajectories = np.full((n, g, len(PATHS), 2, 3, 2, 3), np.nan)
    size = np.zeros((n, g), int)
    for i in range(n):
        limited = masked(current, i)
        for j in range(g):
            value, paths = forecast(old, current, i, j)
            screened, others = forecast(old, limited, i, j)
            np.testing.assert_array_equal(value, screened)
            for tag in PATHS:
                np.testing.assert_array_equal(paths[tag], others[tag])
            bands[i, j] = value
            trajectories[i, j] = predictions(raw["mean"][i, j], paths)
            size[i, j] = len(paths["season"])
    starts, dates, truth, _, means = replay(y, "main")
    np.testing.assert_array_equal(means["pulse"], raw["mean"])
    prior, tests = check_reference(y, starts, dates, truth, means, bands)
    summary = {
        "matched_values": tests,
        "masked_launch_sites": n * g,
        "season_path_counts": size,
        "minimum": size.min(),
        "maximum": size.max(),
        "start": starts,
        "day14": dates[:, -1],
    }
    save("support-" + str(y), summary)
    r = evaluate(current, bands, prior)
    save("bands-" + str(y), r)
    w = score(truth, trajectories)
    save("events-" + str(y), w)
    print(y, tests, "calendar members", size.min(), size.max(), flush=True)
    for region in ("Sacramento", "Feather"):
        final = r[f"{region}_14"]
        print(
            region,
            [(k, round(final[k]["matched"]["0.8"]["cover"], 3)) for k in METHODS],
            flush=True,
        )


if __name__ == "__main__":
    if sys.argv[1:] == ["training"]:
        training()
    elif sys.argv[1:] == ["transfer"]:
        check("chosen")
        archive = precompute(source(2023))
        for year in YEARS[1:]:
            transfer(year, archive)
    else:
        raise RuntimeError("expected training or transfer")
