from fdmr_runner import contest, overlays
from contextlib import closing
import argparse
import json
from pathlib import Path

from clock_check import DAY, END, LIMIT, SITES, date, window


def compare(db, end, days):
    calculated = window(db, end, days)
    expected = {row["day"]: row["paired"] for row in calculated["checks"]}
    observed = overlays.measured_crossings(contest._Observations(db), "cdec", SITES,
                                           "specific_conductance", LIMIT, end-days*DAY-DAY, end)
    assert len(observed) == days
    for i, row in enumerate(observed):
        assert row["day"] == date(end-(days-i)*DAY)
        if row["day"] in expected:
            km, reason = expected[row["day"]]
            assert row["km"] == (round(km, 2) if km is not None else None)
            assert row.get("outside","") == ("missing" if reason == "unstable" else reason)
    summary = {"days": days, "located": sum(r["km"] is not None for r in observed)}
    for name in ("landward", "seaward", "missing"):
        summary[name] = sum(r.get("outside") == name for r in observed)
        assert summary[name] == (calculated["audit"].get("both_"+name, 0) + (
            calculated["audit"].get("both_unstable", 0) if name == "missing" else 0))
    assert summary["located"] == calculated["audit"]["both_inside"]
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Verify the real overlay reader against the independent experiment")
    ap.add_argument("database", type=Path)
    args = ap.parse_args()
    with closing(contest._read_only(args.database)) as db:
        print(json.dumps(dict(recent=compare(db, END, 30), prior=compare(db, END-30*DAY, 365)), indent=2))
