"""Report the three predeclared comparisons without changing issue-time rules."""

import sys

from audit import series
from score import PRIMARY, compare, save, wins
from validate import CASES, EXTRA, WEST

DATES = (*CASES, *EXTRA)
ARMS = (*WEST, "history", "history_split")
PAIR = (("west", "history"), ("west_split", "history_split"), ("west", "history_split"))


def gate(report, base, new):
    tests = {}
    for site in PRIMARY:
        checks = {}
        for case, d in report.items():
            whole = d["whole"][site]
            checks[case] = [wins(whole, new, k, base) for k in ("rmse", "mae")] + [
                wins(d["week2"][site], new, "rmse", base)
            ]
        tests[site] = [c for c, passes in checks.items() if all(passes)]
    losses = []
    for case, d in report.items():
        for site, r in d["whole"].items():
            if r["eligible"] and r[new]["rmse"] > 1.05 * r[base]["rmse"]:
                losses.append([case, site, r[base]["rmse"], r[new]["rmse"]])
    ok = all(len(v) >= 5 and "aug19" in v for v in tests.values()) and not losses
    return {"qualifying": tests, "losses": losses, "advance": ok}


def summarize(check=False):
    report = {case: compare(case, ARMS) for case in DATES}
    for case, rows in report.items():
        for candidate in ARMS[-2:]:
            audit = series(case, candidate)[0]
            assert audit["western"] == series(case, "west")[0]["western"]
            prior = audit["past"]
            assert prior["residual"] < 1e-9 and prior["max_draw"] < 1
            assert prior["begin"] == prior["end"] - 90000 == audit["issue"] - 90000
        print(case, [round(v, 1) for v in prior["increments"]])
        for site in PRIMARY:
            row = rows["whole"][site]
            print(site[:9], *[round(row[k]["rmse"], 2) for k in ("hold", *ARMS[2:])])
    gates = {base + " to " + new: gate(report, base, new) for base, new in PAIR}
    save("history-scores.json", report, check)
    save("history-decisions.json", gates, check)
    print(gates)
    return report


if __name__ == "__main__":
    summarize("--check" in sys.argv)
