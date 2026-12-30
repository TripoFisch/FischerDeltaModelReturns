"""Compare all timing treatments on identical solver records."""

import json
import sys
from pathlib import Path


def report(root):
    cases = [
        json.loads((root / (d + ".json")).read_text())
        for d in ["10-18", "11-02", "11-19"]
    ]
    for doc in cases:
        info = doc["setup"]
        rows = doc["tests"]
        print(
            doc["start"],
            "verified",
            info["stored_verified"],
            "quarters",
            info["quarters"],
            "events",
            info["event_faces"],
            info["event_quarters"],
            "strong",
            info["strong_faces"],
            info["strong_quarters"],
        )
        print(
            "method | % scalars | net/gross error (million m3) | opposite | junction added m3/s | peak added storage (%) | >1% | new dry | max share gap (%) | # over one point | average passage gap m3"
        )
        for method, row in rows.items():
            print(
                method,
                *(
                    f"{v:.6g}"
                    for v in (
                        100 * row["flow_scalar_share"],
                        row["net_error_m3"] / 1e6,
                        row["gross_error_m3"] / 1e6,
                        row["opposite"],
                        row["additional_junction_m3s"],
                        100 * row["peak_storage_extra_fraction"],
                        row["storage_over_1pct"],
                        row["new_nonpositive"],
                        100 * row["peak_share"],
                        row["share_over_1pp"],
                        row["mean_passage_m3"],
                    )
                ),
            )
        print(
            "Original max channel, pool (m3), junction (m3/s), stored index",
            *(
                rows["reference"][key]
                for key in [
                    "peak_channel_residual_m3",
                    "peak_pool_residual_m3",
                    "base_plus_clock_junction_m3s",
                    "peak_storage_index",
                ]
            ),
        )
    return cases


def verify(root):
    pools = json.loads((root / "pools.json").read_bytes())
    weights = json.loads((root / "forcing.json").read_bytes())
    cases = report(root)
    print("original, corrected pump | rms, peak m3, above rounding envelope")
    for doc in cases:
        day = doc["start"]
        meta = doc["setup"]
        r = doc["tests"]
        assert meta["channels"] == 553 and meta["stored_verified"] == 7 * 2 * 553
        assert meta["event_quarters"] == meta["quarters"]
        assert meta["counts"]["bank"] == meta["counts"]["face"] == 0
        assert meta["event_faces"] == r["independent"]["extra_quarters"]
        assert r["global"] == r["reference"]
        assert r["independent"]["additional_junction_m3s"] > 100
        assert r["mean"]["net_error_m3"] < 0.001 and r["mean"]["opposite"] > 0
        for name, z in r.items():
            if name in ["mean", "sampled", "last", "independent"]:
                continue
            assert z["sign_conflicts"] == 0
            assert max(z["gross_error_m3"], z["net_error_m3"]) < 0.001
            assert (
                z["base_plus_clock_junction_m3s"]
                <= r["reference"]["base_plus_clock_junction_m3s"] + 1.0e-8
            )
            assert z["wet_closed"] == z["closed_wet"] == z["new_nonpositive"] == 0
            if name.startswith("guard"):
                tol = float(name.split("_")[0][5:])
                assert z["peak_storage_extra_fraction"] <= tol
                assert z["flow_scalar_share"] < 1.0
                if name.endswith("tv"):
                    assert z["peak_share"] <= 0.01 and z["share_over_1pp"] == 0
        ps = pools[day]
        assert len(ps) == 10 and all(x["steps"] == 3 * meta["quarters"] for x in ps)
        assert (
            ps[0]["name"] == "clifton_court"
            and ps[0]["direct"] == 4
            and sum(x["direct"] for x in ps[1:]) == 0
        )
        assert (
            abs(ps[0]["max_aggregate"] - r["reference"]["peak_pool_residual_m3"])
            < 1.0e-6
        )
        original = weights[day]["right"]
        corrected = weights[day]["driver_default"]
        assert (
            original["above"] == ps[0]["above"]
            and abs(original["peak"] - ps[0]["worst"]) < 1.0e-6
        )
        assert corrected["above"] == 0 and corrected["over100"] == 0
        assert corrected["rms"] < min(
            weights[day][k]["rms"] for k in ["right", "equal", "reverse"]
        )
        print(
            day,
            *[
                (round(a["rms"], 4), round(a["peak"], 3), a["above"])
                for a in (original, corrected)
            ],
        )


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
