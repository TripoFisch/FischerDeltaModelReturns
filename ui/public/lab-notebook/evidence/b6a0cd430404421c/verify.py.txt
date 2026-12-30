"""Verify prior outputs, ground-volume integration and origin-only calculation."""

import numpy as np
from address import digest, save
from fields import HERE, PAIRS, geometry, inputs, read
from forward import issue
from frame import inside, pixel_area, tile, z


def main():
    metadata, data, times = inputs()
    assert metadata == read(HERE / "fields.json")
    for name in ("verified", "optics", "spectral", "overlap"):
        receipt = read(HERE / (name + ".json"))
        for file, sha in receipt["sha256"].items():
            assert digest(HERE / file) == sha
    model, beds, curve = geometry()
    original = read(HERE / "scores.json")
    observed = z[inside]
    n = 0
    errors = []
    matched = 0
    for i, key in enumerate(("majority", "core")):
        for previous, origin in PAIRS:
            run = original[key][origin]
            assert (times[origin] - times[previous]).total_seconds() > 0
            for fold in run["folds"]:
                seed = fold["inputs"]
                phase = fold["phase"]
                earlier, current = (data[date][i] for date in (previous, origin))
                # Score clock at one horizon in isolation. Erase all observations
                # on the opposite side. Hydraulic labels and rates cannot change.
                day = run["next_full"]
                take = tile == phase
                seed2, again = issue(
                    model,
                    beds[i],
                    curve,
                    np.where(take, earlier, -1),
                    np.where(take, current, -1),
                    phase,
                    (times[origin] - times[previous]).total_seconds(),
                    {day: (times[day] - times[origin]).total_seconds()},
                )
                assert seed2["rates"] == seed["rates"]
                for mode, trial in fold["methods"].items():
                    closings = trial["state"]
                    if closings is None:
                        continue
                    assert again[mode][1][day] == closings[day]
                    matched += 1
                    for date, v in closings.items():
                        assert times[date] > times[origin]
                        actual = (
                            float(np.maximum(v["height_m"] - observed, 0.0).sum())
                            * pixel_area
                        )
                        residual = abs(actual + v["removed_m3"] - seed["issue_m3"])
                        assert residual < 1e-4 and v["removed_m3"] >= -1e-5
                        errors.append(residual)
                        n += 1
    assert n == 416 and matched == 96
    stats = read(HERE / "spectral.json")
    for moment in stats["days"].values():
        for row in moment["scores"].values():
            for counts in row["agrees_at_split"].values():
                assert sum(counts.values()) == row["split"]
    for mask in read(HERE / "overlap.json")["summary"].values():
        count = mask["support"]["common"]
        for row in mask["archived"].values():
            low, high = row["conditional_interval_on_common"]
            assert 0 <= low <= row["original_on_common"] <= high <= count
    report = {
        "exact_storage_comparisons": n,
        "maximum_error_m3": max(errors),
        "single_lead_recomputed": matched,
        "sha256": {
            k: digest(HERE / k)
            for k in ("verify.py", "overlap.json", "scores.json", "fields.json")
        },
    }
    print(report)
    save(HERE / "checks.json", report)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
