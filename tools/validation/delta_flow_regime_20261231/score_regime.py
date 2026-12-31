"""Compare identical measured targets and isolate later leads on the three waterways."""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import patch

import score_salt
from regime import NAMES
from score_flow import PIN as ANCESTOR

PIN = "6bf758c34c4a957831b136de81eb917de070e52d0193a34ae39d5966ff8995e1"
FOCUS = ("FPT", "SRH", "GSS", "SDC")
PRIMARIES = ("GSS", "SDC")
START = int(datetime(2026, 12, 15, tzinfo=UTC).timestamp())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("dest", type=Path)
    a = p.parse_args()
    assert json.loads((a.dest / "seal.json").read_text())["archive"] == ANCESTOR
    old = score_salt.bands

    def bands(r, day, obs, target):
        yield from old(r, day, obs, target)
        if r["block"] == "full":
            if day >= 8:
                yield "second"
            if not START <= obs < START + 3 * 86400:
                yield "without"
                if day >= 8:
                    yield "second_without"
                if day == 14:
                    yield "d14_without"

    with (
        patch.object(score_salt, "PIN", PIN),
        patch.object(score_salt, "TRIALS", ("six", "lasting", *NAMES)),
        patch.object(score_salt, "bands", bands),
    ):
        sample = score_salt.recover(a.store, a.dest)
        assert score_salt.reproduce(sample) == 56418
        for row, day, obs, target, e in sample:
            if row["site"] not in FOCUS or day == 1:
                assert all(
                    e.get(m, e["issued"]) == e.get("lasting", e["issued"])
                    for m in NAMES
                )
        stats, network = score_salt.score(sample)
    q = "specific_conductance"
    compare = {
        (r["window"], r["method"], r["site"]): r["rmse"]
        for r in stats
        if r["view"] == "all" and r["quantity"] == q
    }
    group = {
        (r["window"], r["method"]): r
        for r in network
        if r["view"] == "all" and r["quantity"] == q
    }
    checks = []
    for m in NAMES:
        report = {"method": m}
        for window in ("full", "d14", "late", "latest", "second"):
            for s in FOCUS:
                v = compare[window, m, s]
                ref = compare[window, "lasting", s]
                if s not in PRIMARIES:
                    report[window + "_" + s] = v <= 1.1 * ref
                elif window in ("full", "d14"):
                    report[window + "_" + s] = all(
                        v < compare[window, b, s] for b in ("lasting", "issued", "DSM2")
                    )
                elif window == "late":
                    report[window + "_" + s] = v <= ref
        report["beats_steady"] = any(
            compare["d14", m, k] < compare["d14", "steady", k] for k in PRIMARIES
        )
        for w in ("full", "d14"):
            report[w + "_all"] = all(
                group[w, m][k] <= group[w, "lasting"][k] for k in ("rmse", "mae")
            )
        report["passes"] = all(v for v in report.values() if isinstance(v, bool))
        checks.append(report)
    score_salt.save(a.dest / "summary.csv", network)
    score_salt.save(a.dest / "checks.csv", checks)
    score_salt.save(
        a.dest / "stations.csv",
        [
            r
            for r in stats
            if r["view"] in {"all", "eligible"}
            and (
                r["window"]
                in {"d01", "full", "d14", "late", "latest", "full_exact", "second"}
                or r["site"] in FOCUS
            )
        ],
    )
    print(checks)


if __name__ == "__main__":
    main()
