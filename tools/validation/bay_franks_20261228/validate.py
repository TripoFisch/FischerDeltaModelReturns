"""Run the frozen checks on subsequent windows and the western restart."""

import sys

from exchange import CASES

from audit import series
from score import PRIMARY, compare, decide, save, tally

EXTRA = ("aug19", "oct18")
MORE = ("reference", "separate")
WEST = (*MORE, "west", "west_split")


def pair(data, baseline, candidate):
    # Change labels locally so the exact same gates run against both baselines.
    def relative(row):
        return dict(row, reference=row[baseline], separate=row[candidate])

    v = {
        k: {b: {n: relative(r) for n, r in rows.items()} for b, rows in d.items()}
        for k, d in data.items()
    }
    out = decide(v, "separate")
    if len(v) == 2:
        out["advance"] = (
            all(min(row) == 2 for row in out["sites"].values()) and not out["losses"]
        )
    return out


def evaluate(extra=False, check=False):
    groups = EXTRA if extra else CASES
    stem = "additional" if extra else "western"
    arms = MORE if extra else WEST
    report = {c: compare(c, arms) for c in groups}
    if extra:
        tests = {"split": pair(report, *MORE)}
    else:
        report.update({c: compare(c, arms) for c in EXTRA})
        tests = {}
        for label, dates in [("original", CASES), ("additional", EXTRA)]:
            subset = {c: report[c] for c in dates}
            tests[label] = pair(subset, "west", "west_split")
    save(stem + "-scores.json", report, check)
    save(stem + "-decisions.json", tests, check)
    for case, bands in report.items():
        full = bands["whole"]
        if not extra:
            m = series(case, "west")[0]["western"]
            assert m == series(case, "west_split")[0]["western"]
            print(
                "restart",
                [
                    (
                        r["site"],
                        round(r["difference"], 1) if "difference" in r else "skipped",
                    )
                    for r in m["gauges"]
                ],
            )
        print(case, *[tally(full, a, "hold") for a in arms])
        for name in (
            *PRIMARY,
            "False River near Oakley",
            "Dutch Slough at Jersey Island",
        ):
            row = full[name]
            print(
                name[:9],
                row["n"],
                *[round(row[k]["rmse"], 2) if row[k] else "-" for k in ("hold", *arms)],
            )
    print(tests)
    return report


if __name__ == "__main__":
    evaluate("--additional" in sys.argv, "--check" in sys.argv)
