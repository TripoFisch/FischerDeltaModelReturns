"""Rebuild the common-support shoreline verification from public summaries."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_pondchannels import check_capture, load, tally


def best(scores):
    return bool(
        scores
        and scores["pondflux_pool"]
        < min(v for k, v in scores.items() if k != "pondflux_pool")
    )


def inspect(folder):
    x = check_capture(folder, "liberty")
    locations = load(ROOT / "pondsites-checks.json")["candidates"]
    assert [r[:3] for r in locations] == [["cdec", "LIB", "liberty"]]
    previous = load(ROOT / "pondchannels.json")["issues"]
    pairs = {}
    for day, row in x["issues"].items():
        assert row["certified"] == previous[day]["certified"]
        old = previous[day]["stations"]["LIB"]
        assert all(row[k] == old[k] for k in ("n", "days", "lag_s", "prior", "after"))
        assert (
            ("levels" in row)
            == ("changes" in row)
            == ("bands" in old and row["daily_pairs"] >= 100)
        )
        if "levels" not in row:
            continue
        assert (
            row["levels"]["n"] == row["n"] and row["changes"]["n"] == row["daily_pairs"]
        )
        for key, val in old["bands"]["all"]["rmse"].items():
            assert (
                val == row["levels"]["rmse"][key if key == "hold" else key + "_channel"]
            )
        pairs[(day, "LIB")] = row
    result = {}
    for field in ("levels", "changes"):
        a = tally({k: v[field] for k, v in pairs.items()})
        if a:
            del a["omit_site"]
            n = sum(best(x) for x in a["start"].values())
            passes = (
                best(a["equal"])
                and n >= 5
                and all(best(v) for v in a["omit_start"].values())
            )
        else:
            n = 0
            passes = False
        result[field] = {"passes": passes, "wins": n, "detail": a}
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    q = inspect(ROOT)
    assert q == load(ROOT / "liberty-checks.json")
    print("Liberty Island", {k: r["passes"] for k, r in q.items()})
