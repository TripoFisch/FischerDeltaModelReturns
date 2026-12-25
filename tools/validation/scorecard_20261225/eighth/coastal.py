"""Verify storage, crest timing, coverage and station comparisons offline."""

from datetime import datetime

from gates import HERE as PREVIOUS
from gates import read
from verdict import KB, verify

CASES = (
    [
        (scenario, event, grid)
        for scenario in ("faces", "vector")
        for event, grid in [("sandy", 8), ("sandy", 5), ("dec", 8), ("jan", 8)]
    ]
    + [(name, "sandy", 8) for name in ("volume", "calm", "halfstep", "field")]
    + [("field", "sandy", 5)]
)


def assess():
    out = {}
    previous = PREVIOUS / "evidence"
    masks = read("weather", previous)
    for mode, event, scale in CASES:
        key = f"{mode}_{event}_{scale}"
        row = read("storage_" + key)
        ref = read(f"inlet_banks_{event}_{scale}", previous)
        assert row["mode"] == mode and row["locations"] == ref["locations"]
        assert row["ports"] == ref["ports"] and min(row["ports"]) >= 3
        audit = row["checks"]
        assert (
            audit["lost"] == 0
            and 0 <= audit["closure"] < 1e-9
            and 0 < audit["peakCourant"] < 1
        )
        assert abs(sum(audit["exchange"]) - audit["storage"]) < 1
        assert (
            0 <= min(row["storage_m3"]) and max(row["storage_m3"]) <= audit["peakFlood"]
        )
        ports = row["propagation"]
        out[key] = {
            "volume": audit["peakFlood"],
            "area": audit["maxFloodArea"],
            "gains_m": [r["level"] - ports[1]["level"] for r in ports[5:7]],
            "sites": {},
        }
        for site, r in row["sites"].items():
            w = r["wind"]
            old = ref["sites"][site]
            assert r["plain"] == old["plain"]
            assert (
                w["n"] == old["wind"]["n"] and w["observed"] == old["wind"]["observed"]
            )
            if event == "sandy":
                t = r["trace"]
                assert t["first"] == masks["first"] and t["interval"] == 360
                assert t["observed"] == old["trace"]["observed"] and len(
                    t["model"]
                ) == len(row["storage_m3"])
                valid = [
                    None if i in masks["excluded"][site] else v
                    for i, v in enumerate(t["observed"])
                ]
                verify(dict(t, observed=valid), w)
            if site == KB and event == "sandy":
                assert t["observed"].count(None) == 220 and r["observed"] is None
                peak = r["peak_only"]
                delta = max(t["model"]) - 4.20624
                assert abs(delta - peak["difference_m"]) < 1e-9
                lag = (
                    datetime.fromisoformat(peak["time"])
                    - datetime.fromisoformat("2012-10-30T00:54:00Z")
                ).total_seconds() / 60
                assert lag == peak["lag_minutes"]
                ok = False
            else:
                delta = w["delta_m"]
                rise, lag, fall = w["lag_min"]
                ok = (
                    abs(delta) <= 0.1
                    and abs(lag) <= 15
                    and max(abs(rise), abs(fall)) <= 30
                    and w["rmse"] < r["plain"]["rmse"]
                )
            assert ok == r["passes"]
            out[key]["sites"][site] = {
                "delta_m": delta,
                "lag_min": lag,
                "n": w["n"],
                "rmse": w["rmse"],
                "passed": ok,
            }
    assert not any(
        r["passed"]
        for k, v in out.items()
        if "sandy" in k
        for s, r in v["sites"].items()
        if s == KB
    )
    return out


if __name__ == "__main__":
    for k, r in assess().items():
        print(
            k,
            round(r["volume"] / 1e6, 1),
            *[round(v, 2) for v in r["gains_m"]],
            *[round(100 * v["delta_m"], 2) for v in r["sites"].values()],
        )
