"""Distributions on neighboring leads, earlier seasons and reflected errors."""

from unittest.mock import patch
import numpy as np
import temperature_ranges as study

ALT = ("reflected_local", "reflected_group", "reflected_mix", "nearby", "calendar")


def weighted_quantiles(values, mass, p):
    ix = np.argsort(values, axis=0)
    cdf = np.cumsum(mass[ix], axis=0)
    return np.array(
        [values[ix[np.argmax(cdf >= r - 1.0e-12, axis=0), [0, 1]], [0, 1]] for r in p]
    )


def balanced(a, b):
    return np.vstack([a, b]), np.r_[
        np.full(len(a), 0.5 / len(a)), np.full(len(b), 0.5 / len(b))
    ]


def arguments(local, group, nearby, previous):
    for k, errors in enumerate((local, group, None)):
        if errors is not None:
            mass = np.full(len(errors), 1.0 / len(errors))
            rank = int(np.ceil(0.8 * (len(errors) + 1)))
            size = np.sort(abs(errors), axis=0)[rank - 1]
        else:
            errors, mass = balanced(local, group)
            size = weighted_quantiles(abs(errors), mass, [0.8])[0]
        yield (
            np.vstack([errors, -errors]),
            np.tile(0.5 * mass, 2),
            np.array([-size, size]),
        )
    weights = np.full(len(nearby), 1.0 / len(nearby))
    yield nearby, weights, weighted_quantiles(nearby, weights, (0.1, 0.9))
    if previous:
        errors, mass = balanced(group, np.vstack(previous))
        yield errors, mass, weighted_quantiles(errors, mass, (0.1, 0.9))


def run(p, truth, ranges, history):
    residual = truth[..., None] - p
    rows = []
    for i in range(len(p)):
        for d in range(14):
            stop = i - d - 1
            if stop < 20:
                continue
            past = residual[max(0, stop - 56) : stop, :, d]
            group = study.eligible(past)
            if len(group) < 60:
                continue
            prev = [study.eligible(y[max(i - 28, 0) : i + 29, :, d]) for y in history]
            adjacent = []
            for lead in range(max(d - 2, 0), min(14, d + 3)):
                end = i - lead - 1
                assert (end - 1) + (lead + 1) < i
                source = study.eligible(residual[max(0, end - 56) : end, :, lead])
                adjacent.append(source * np.sqrt((d + 1) / (lead + 1)))
            nearby = np.vstack(adjacent)
            for j, x in enumerate(p[i, :, d]):
                local = study.eligible(past[:, j])
                if len(local) < 20 or not np.isfinite(x).all():
                    continue
                bounds = []
                probabilities = []
                for v, weight, interval in arguments(local, group, nearby, prev):
                    bounds.append(interval + x)
                    probabilities.append(
                        [
                            weight @ ((v + x >= a) & (v + x <= b))
                            for a, b in ranges.values()
                        ]
                    )
                if np.isfinite(truth[i, j, d]):
                    rows.append(
                        (
                            i,
                            d + 1,
                            j,
                            len(local),
                            len(group),
                            truth[i, j, d],
                            x,
                            bounds,
                            probabilities,
                        )
                    )
    history.append(residual)
    return [np.asarray(col) for col in zip(*rows, strict=True)]


def main():
    ranges = study.limits()
    hist = {}
    years = {}
    for year in (2023, 2024, 2026):
        results = years[str(year)] = {}
        names, groups, p, y = study.issues(year)
        for group, sites in groups.items():
            ix = [names.index(s) for s in sites]
            rows = run(p[:, ix], y[:, ix], ranges, hist.setdefault(group, []))
            with np.load(study.HERE / f"bands-{year}-{group}.npz") as z:
                assert z["names"].tolist() == list(sites)
                for label, values in zip(
                    "issue lead site support pooled truth forecasts".split(), rows
                ):
                    np.testing.assert_array_equal(z[label], values)
            with patch.object(study, "NAMES", ALT[:-1] if year == 2023 else ALT):
                results[group] = study.summarize(rows, ranges)
            print(year, group, len(rows[0]))
    study.put("alternatives-summary.json", dict(ranges=ranges, years=years))


if __name__ == "__main__":
    main()
