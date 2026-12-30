"""Review the registered transfer and laboratory outcomes without rebuilding."""

from pathlib import Path
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent


def read(file):
    return json.loads((HERE / (file + ".json")).read_bytes())


def main():
    previous = read("bench")
    candidate = read("corrected")
    flows = read("transfers")
    assert (
        flows["original"]["source"]
        == previous["source"]
        == "56b8b13896ddc5b40bf8c04afe7a7e73bbb8ba1b2eb50340e4116275023292ae"
    )
    assert flows["corrected"]["source"] == candidate["source"]
    assert (
        candidate["source"]
        == hashlib.sha256(
            (HERE.parents[2] / "crates/fdmr-math/src/shallow2d.rs").read_bytes()
        ).hexdigest()
    )
    assert (
        candidate["input"]
        == previous["input"]
        == read("../delta_flood_field_20261230/sources")["sha256"]["water.docx"]
    )
    assert previous["primary_points"] == candidate["primary_points"] == 765
    results = []
    for key in ("original", "corrected"):
        rows = flows[key]["cases"]
        assert len(rows) == 100
        misses = 0
        ids = []
        for r in rows:
            ids.append(tuple(r[n] for n in ("scheme", "bed", "forcing", "seconds")))
            start = r["start_m3"]
            expected = max(r["prescribed_m3s"] * r["seconds"], -start)
            passed = r["passed_m3"]
            assert start + passed >= -1e-10
            assert math.isclose(r["available_transfer_m3"], expected, abs_tol=1e-12)
            for x in ("summed_faces_m3", "storage_delta_m3"):
                assert abs(passed - r[x]) < 1e-8
            if abs(passed - expected) > 1e-8:
                assert r["bed"] != "wet" and r["forcing"] not in ("stage", "bank")
                misses += 1
            if key == "corrected":
                assert abs(passed - expected) < 1e-8
                if expected:
                    assert abs(passed / expected - 1.0) < 1e-8
        assert len(set(ids)) == 100
        results.append(misses)
    assert results == [46, 0]
    for old, new in zip(
        flows["original"]["cases"], flows["corrected"]["cases"], strict=True
    ):
        for key in ("scheme", "bed", "forcing", "seconds", "prescribed_m3s"):
            assert new[key] == old[key]
        if old["bed"] == "wet" or old["forcing"] in ("stage", "bank"):
            assert abs(old["passed_m3"] - new["passed_m3"]) < 1e-10
    n = 0
    for setup, a in previous["results"].items():
        for bed, item in a.items():
            for mode in ("explicit", "implicit"):
                o = item[mode]
                c = candidate["results"][setup][bed][mode]
                for row in (o, c):
                    assert not row["reduction"]["material"]
                    assert not row["reduction"]["extra_wet_error"]
                    ledger = row["ledger"]
                    for f in (
                        "water_balance_m3",
                        "dye_balance_m3",
                        "lake_error",
                        "max_cell_balance_m3",
                    ):
                        assert ledger[f] < 1e-8
                    assert (
                        ledger["max_tracer_overshoot"] < 1e-6
                        and ledger["minimum_m"] >= -1e-12
                    )
                    assert row.get("max_vs_row_mm", 0.0) < 0.01
                assert c["ledger"]["outlet_difference_m3"] < 1e-10
                for f in (
                    "mae_mm",
                    "peak_mae_mm",
                    "arrival_sample_mae_s",
                    "wet_errors",
                ):
                    assert abs(o["measured"][f] - c["measured"][f]) < 0.005
                n += 1
    assert n == 48
    print("100 paired boundary checks and 48 paired native laboratory cases passed")


if __name__ == "__main__":
    assert __debug__
    main()
