"""Refresh the frequency of detections without changing the historical calendar shape."""

from bass_samples import PERIODS, SURVEYS, HERE, read
from bass_calendar import train, rates, calibrate, metrics, describe, confirm

LABELS = ("shared", "local", "updated", "flat")
ORIGINAL = LABELS[:2]


def renew(observations, frozen, year, gap):
    assert gap in (1, 2)
    end = year - gap - 1
    window = [r for r in observations if end - 9 <= r[0] <= end]
    estimates = {}
    for gear, old in frozen.items():
        history = [r for r in window if r[1] == gear]
        if not history:
            continue
        value, _, effort = rates(history)
        estimates[gear] = dict(
            shared=old["shared"],
            local=old["local"],
            flat=[value] * 12,
            updated=calibrate(value, old["shared"], effort),
        )
    return estimates


def build(data, frozen, first, final, gap, full):
    rows = []
    target = [r for r in data["tows"] if first <= r[0] <= final]
    for year in range(first, final + 1):
        fits = renew(data["tows"], frozen, year, gap)
        for t, g, m, n, y in target:
            if t != year or g not in fits:
                continue
            rows.append((t, g, m, n, y, {k: v[m - 1] for k, v in fits[g].items()}))
    result = describe(rows, LABELS) if full else metrics(rows, LABELS)
    result["total"] = sum(r[3] for r in target)
    result["omitted"] = result["total"] - result["n"]
    if result["omitted"]:
        # The aggregate date totals cover all gears. Never use them for a subset.
        result["dates"] = 0
    else:
        result["dates"] = sum(n for t, g, n in data["positive_days"] if first <= t <= final and g == "all")
    if full:
        result["drop"] = {
            str(year): metrics([r for r in rows if r[0] != year], LABELS) for year in range(first, final + 1)
        }
    return result


def check(row, stress):
    rate = []
    season = []
    if any(r["n"] < 0.95 * r["total"] or r["hits"] < 20 or r["dates"] < 15 for r in (row, stress)):
        return ["coverage"], ["coverage"]
    pred = row["updated"]
    error = abs(pred["expected"] - row["hits"])
    for old in ORIGINAL:
        if error >= abs(row[old]["expected"] - row["hits"]):
            rate.append("total vs " + old)
        for k in ("brier", "loss"):
            if pred[k] >= row[old][k]:
                rate.append(k + " vs " + old)
        if any(v["updated"]["loss"] > v[old]["loss"] for v in row["drop"].values()):
            rate.append("year vs " + old)
        if stress["updated"]["loss"] > stress[old]["loss"]:
            rate.append("fractional vs " + old)
    for k in ("brier", "loss"):
        if pred[k] >= row["flat"][k]:
            season.append(k + " vs flat")
    if error > 0.25 * row["hits"]:
        season.append("calibration")
    return rate, season


def run(data):
    fits = {mode: train(data, mode) for mode in ("all", "without_fractional")}
    cases = {}
    for name in SURVEYS:
        for a, b in PERIODS[1:]:
            for gap in (1, 2):
                row, stress = [
                    build(data[name][mode], model[name], a, b, gap, mode == "all")
                    for mode, model in fits.items()
                ]
                rate, season = check(row, stress)
                cases[f"{name}-{a}-{gap}"] = dict(
                    all=row, without_fractional=stress, rate_failed=rate, season_failed=season
                )
    improved = all(not x["rate_failed"] for x in cases.values())
    return dict(
        cases=cases,
        rate_improved=improved,
        recommend=improved and all(not x["season_failed"] for x in cases.values()),
    )


if __name__ == "__main__":
    out = run(read(HERE / "calendar-inputs.json"))
    confirm("renewal-results.json", out)
    print(out["rate_improved"], out["recommend"])
    for key, case in out["cases"].items():
        row = case["all"]
        print(key, row["hits"], case["rate_failed"], case["season_failed"])
        for label in ("shared", "updated", "flat"):
            print(
                label,
                *(
                    round(row[label][k], 7) if row[label][k] is not None else None
                    for k in ("expected", "brier", "loss", "auc")
                ),
            )
