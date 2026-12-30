"""Verify the adaptive partition experiments without rerunning a solver."""

import json
import statistics as st
import sys
from pathlib import Path


def report(path):
    rows = json.loads(path.read_bytes())
    assert len(rows) == 120
    rows.extend(json.loads(path.with_name("matched.json").read_bytes()))
    lookup = {(r["period"], r["mode"], r["shape"], r["method"]): r for r in rows}
    assert len(lookup) == 200
    print(
        "seconds method | pieces, total gross error, peak passage error, empty shown/actual, false entry, missed entry, MAE by scheme, peak gap, final gap"
    )
    for period in (3600, 5400):
        for method in (
            "minute",
            "quarter",
            "uniform",
            "passage",
            "edges",
            "edges_even",
            "edges_minimax",
            "both",
            "both_even",
            "both_minimax",
        ):
            records = [
                v for v in rows if v["period"] == period and v["method"] == method
            ]
            assert len(records) == 10
            empty = actual = miss = extra = pieces = 0
            gross = 0.0
            err = {"semi-implicit": [], "explicit": []}
            peak = []
            end = []
            for r in records:
                ref = lookup[(period, r["mode"], r["shape"], "minute")]
                cuts = r["cuts"]
                assert cuts == sorted(set(cuts)) and {0, period // 60} <= set(cuts)
                if method in ("uniform", "passage"):
                    assert len(cuts) == 1 + period // 300
                if "_" in method:
                    base = lookup[(period, r["mode"], r["shape"], method.split("_")[0])]
                    for first in range(0, period // 60, 15):
                        assert sum(first < i <= first + 15 for i in cuts) == sum(
                            first < i <= first + 15 for i in base["cuts"]
                        )
                pieces += len(cuts) - 1
                assert (
                    r["max_cut_error"] < 1.0e-6
                    and r["junction"] < 1.0e-6
                    and abs(r["net"] - ref["net"]) < 1.0e-6
                )
                gross += abs(r["gross"] - ref["gross"])
                assert len(r["trials"]) == 18
                for x, y in zip(r["trials"], ref["trials"], strict=True):
                    assert (x["seed"], x["lag"]) == (y["seed"], y["lag"])
                    assert x["mass_error"] < 1.0e-9
                    assert (
                        x["peak"] == max(x["series"])
                        and x["last"] == x["series"][-1]
                        and x["minutes"] == sum(x["series"])
                        and len(x["series"]) == period // 60 - x["lag"]
                    )
                    if r["shape"] == "closed":
                        assert x["peak"] == 0
                    empty += x["empty"]
                    actual += x["empty_actual"]
                    miss += x["peak"] == 0 and y["peak"] > 0
                    extra += x["peak"] > 0 and y["peak"] == 0
                    peak.append(abs(x["peak"] - y["peak"]))
                    end.append(abs(x["last"] - y["last"]))
                    err[r["mode"]].extend(
                        abs(a - b)
                        for a, b in zip(x["series"], y["series"], strict=True)
                    )
            print(
                period,
                method,
                pieces,
                round(gross, 5),
                round(max(r["max_face_error"] for r in records), 4),
                empty,
                actual,
                extra,
                miss,
                *[round(st.mean(v), 5) for v in (*err.values(), peak, end)],
            )


if __name__ == "__main__":
    report(
        (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
        / "adaptive.json"
    )
