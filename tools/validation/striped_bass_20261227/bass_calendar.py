"""Do the seasons in two Bay survey programs transfer to later survey samples?"""

from collections import defaultdict
from math import fsum, isclose, log, log1p

from bass_samples import HERE, PERIODS, SURVEYS, read
from bass_calendar_inputs import snapshot

METHODS = ("constant", "shared", "local")
BASELINES = METHODS[:2]


def rates(items):
    """One record per month. Smooth each month towards the long-run detection rate."""
    counts = [[0, 0] for _ in range(12)]
    for year, gear, m, n, y in items:
        assert 1 <= m <= 12 and 0 <= y <= n and n > 0
        counts[m - 1][0] += n
        counts[m - 1][1] += y
    effort = sum(n for n, y in counts)
    assert effort
    average = (sum(y for n, y in counts) + 0.5) / (effort + 1)
    curve = [(y + effort / 12 * average) / (n + effort / 12) for n, y in counts]
    return average, curve, counts


def calibrate(average, curve, counts):
    base = fsum(p * n for p, (n, y) in zip(curve, counts)) / sum(n for n, y in counts)
    values = [x * average / base for x in curve]
    assert all(0 < p < 1 for p in values)
    return values


def train(inputs, variant="all", start=1980, end=2004):
    raw = {s: [r for r in inputs[s][variant]["tows"] if start <= r[0] <= end] for s in SURVEYS}
    _, pooled, _ = rates([r for group in raw.values() for r in group])
    result = {}
    for name, group in raw.items():
        fits = {}
        for gear in sorted({r[1] for r in group}):
            average, local, counts = rates([r for r in group if r[1] == gear])
            fits[gear] = dict(
                constant=[average] * 12,
                shared=calibrate(average, pooled, counts),
                local=calibrate(average, local, counts),
            )
        result[name] = fits
    return result


def squared(p, n, y):
    return y * (1 - p) * (1 - p) + (n - y) * p * p


def auc(entries):
    """Count concordant positive-negative pairs, half-crediting tied probabilities."""
    groups = defaultdict(lambda: [0, 0])
    for p, n, y in entries:
        groups[p][0] += y
        groups[p][1] += n - y
    pos = neg = twice = 0
    for _, (hits, misses) in sorted(groups.items()):
        twice += hits * (2 * neg + misses)
        neg += misses
        pos += hits
    return twice / (2 * pos * neg) if pos * neg else None


def metrics(rows, methods=METHODS):
    count = sum(n for t, g, m, n, y, p in rows)
    positives = sum(y for t, g, m, n, y, p in rows)
    result = dict(n=count, hits=positives)
    if not count:
        return result
    for method in methods:
        cells = [(values[method], n, y) for t, g, m, n, y, values in rows]
        result[method] = dict(
            expected=fsum(p * n for p, n, y in cells),
            brier=fsum(squared(p, n, y) for p, n, y in cells) / count,
            loss=fsum(-y * log(p) - (n - y) * log1p(-p) for p, n, y in cells) / count,
            auc=auc(cells),
        )
    return result


def scored(rows, fit):
    return [
        (t, g, m, n, y, {key: q[m - 1] for key, q in fit[g].items()}) for t, g, m, n, y in rows if g in fit
    ]


def describe(rows, methods=METHODS):
    total = metrics(rows, methods)
    total["years"] = {
        str(year): metrics([r for r in rows if r[0] == year], methods)
        for year in sorted({r[0] for r in rows})
    }
    total["months"] = {str(m): metrics([r for r in rows if r[2] == m], methods) for m in range(1, 13)}
    total["gears"] = {
        g: metrics([r for r in rows if r[1] == g], methods) for g in sorted({r[1] for r in rows})
    }
    return total


def paired(fits, holding):
    result = {}
    for lead, record in holding.items():
        assert all(g in fits for g, m, n, y, ss in record["cells"])
        selected = scored([(0, g, m, n, y) for g, m, n, y, ss in record["cells"]], fits)
        row = metrics(selected)
        assert row["n"] == record["matched"]
        row["total"] = record["total"]
        row["age_days"] = record["age_days"]
        if row["n"]:
            row["held_brier"] = fsum(ss for g, m, n, y, ss in record["cells"]) / row["n"]
        result[lead] = row
    return result


def passes(row, sensitivity=False):
    failures = []
    if not row["total"] or row["n"] < 0.95 * row["total"] or row["hits"] < 20 or row["dates"] < 15:
        failures.append("coverage")
    if not row["n"]:
        return failures
    if not sensitivity and abs(row["local"]["expected"] - row["hits"]) > 0.25 * row["hits"]:
        failures.append("calibration")
    for ref in BASELINES:
        if sensitivity:
            if row["local"]["loss"] > row[ref]["loss"]:
                failures.append("fractional vs " + ref)
            continue
        for key in ("brier", "loss"):
            if row["local"][key] >= row[ref][key]:
                failures.append(key + " vs " + ref)
        if any(r["local"]["loss"] > r[ref]["loss"] for r in row["omit_year"].values()):
            failures.append("year sensitivity vs " + ref)
    return failures


def experiment(data):
    fits = {key: train(data, key) for key in ("all", "without_fractional")}
    results = {}
    for name in SURVEYS:
        for a, b in PERIODS[1:]:
            report = {}
            failures = []
            for variant, models in fits.items():
                record = data[name][variant]
                selected = [r for r in record["tows"] if a <= r[0] <= b]
                model = models[name]
                rows = scored(selected, model)
                row = metrics(rows) if variant != "all" else describe(rows)
                row["total"] = sum(r[3] for r in selected)
                assert row["total"] == row["n"]  # positive dates and station controls require all gears
                row["dates"] = sum(n for y, g, n in record["positive_days"] if a <= y <= b and g == "all")
                if variant == "all":
                    row["omit_year"] = {
                        str(year): metrics([r for r in rows if r[0] != year]) for year in range(a, b + 1)
                    }
                    row["holding"] = paired(model, data[name]["holding"][str(a)])
                failures.extend(passes(row, variant != "all"))
                report[variant] = row
            report["failed"] = failures
            results[f"{name}-{a}"] = report
    return dict(models=fits, periods=results, advance=all(not r["failed"] for r in results.values()))


def verify(result, expected):
    if isinstance(expected, float):
        assert isclose(result, expected, abs_tol=1e-14, rel_tol=1e-13)
    elif isinstance(expected, list):
        assert len(result) == len(expected)
        for a, b in zip(result, expected):
            verify(a, b)
    elif isinstance(expected, dict):
        assert result.keys() == expected.keys()
        for key in expected:
            verify(result[key], expected[key])
    else:
        assert result == expected


def confirm(filename, output):
    path = HERE / filename
    if path.exists():
        verify(output, read(path))
    else:
        snapshot(path, output)


if __name__ == "__main__":
    out = experiment(read(HERE / "calendar-inputs.json"))
    confirm("calendar-results.json", out)
    for key, item in out["periods"].items():
        r = item["all"]
        print(key, item["failed"], r["n"], r["hits"], r["dates"])
        for m in METHODS:
            print(m, *(round(r[m][k], 7) for k in ("expected", "brier", "loss", "auc")))
        print(
            "held day14",
            r["holding"]["14"]["n"],
            r["holding"]["14"]["held_brier"],
            r["holding"]["14"]["local"]["brier"],
        )
