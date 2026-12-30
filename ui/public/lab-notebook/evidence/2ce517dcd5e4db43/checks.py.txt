"""Independent checks and summary of encoded transfers and hourly native tracks."""

import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).parent


def verify():
    transfers = {}
    outcomes = {}
    conflict = {}
    for day in ("10-18", "11-02", "11-19"):
        data = json.loads((ROOT / (day + ".json")).read_bytes())
        assert day == data["start"]
        r = data["tests"]
        assert data["setup"]["quarters"] == (1328 if day == "11-19" else 1344)
        print(
            day,
            "flow  | sign disagreements | peak junction increase m3/s | split error forward / reverse % | best bytes | % of full | pass",
        )
        for label, x in r.items():
            peak = (
                x["base_plus_clock_junction_m3s"]
                - r["full"]["base_plus_clock_junction_m3s"]
            )
            error = max(x["gross_error_m3"], x["net_error_m3"]) / data["setup"]["gross"]
            costs = []
            for k, z in x.get("bytes", {}).items():
                assert len(x["daily"][k]) == data["setup"]["days"]
                assert sum(x["daily"][k]) == z
                costs.append(z)
            size = min(costs) if costs else 0
            ratio = size / min(r["full"]["bytes"].values())
            ok = (
                not any(
                    x[j]
                    for j in (
                        "sign_conflicts",
                        "closed_wet",
                        "new_nonpositive",
                        "wet_closed",
                    )
                )
                and max(x["peak_share"], x["peak_reverse"]) <= 0.01
                and x["peak_storage_extra_fraction"] <= 0.001
                and error < 1e-6
                and peak <= 0.0005
            )
            if label in ("limited", "curve"):
                ok &= x["additional_junction_m3s"] <= 0.0005
            print(
                label,
                x["sign_conflicts"],
                f"{peak:.7f}",
                f"{100 * x['peak_share']:.4f}",
                f"{100 * x['peak_reverse']:.4f}",
                size or "-",
                f"{ratio * 100:.2f}" if size else "-",
                ok,
            )
            transfers.setdefault(label, []).append((ok, ratio if size else None))
        results = json.loads((ROOT / ("motion-" + day + ".json")).read_bytes())
        total = results["released"]
        assert total == 6636 and results["day"] == day
        rows = results["results"]
        keyed = {(x["block"], x["method"], x["seed"], x["direction"]): x for x in rows}
        assert len(keyed) == len(rows) == 5 * 13 * 3 * 2
        for x in rows:
            assert 0 <= x["gone"] <= x["outside"] <= total
            assert 0 <= x["lost_difference"] <= x["places"] <= x["bins"] <= total
            b = keyed[x["block"], "reference", x["seed"], x["direction"]]
            assert x["quarter"] == b["quarter"] and x["changes"] == b["changes"]
            assert abs(x["gone"] - b["gone"]) == x["lost_difference"]
            assert b["places"] == b["bins"] == 0
        for item in results["signs"]:
            assert item["samples"] == 60 * 2 * 553
            assert 0 <= item["opposed"] <= item["mismatch"] <= item["samples"]
            conflict.setdefault(item["method"], []).append(item["mismatch"])
        for direction in (1, -1):
            print(
                day,
                direction,
                " | mean place / bin / mass difference % | worst mass % | average outside channels % | pass",
            )
            for method in dict.fromkeys(x["method"] for x in rows):
                take = [
                    x
                    for x in rows
                    if x["direction"] == direction and x["method"] == method
                ]
                assert len(take) == 15
                p, b, m, o = (
                    mean(x[k] for x in take) * 100 / total
                    for k in ("places", "bins", "lost_difference", "outside")
                )
                worst = max(x["lost_difference"] for x in take) * 100 / total
                controls = [
                    [keyed[x["block"], a, x["seed"], direction] for x in take]
                    for a in ("sample", "five")
                ]
                ok = all(
                    p < mean(c["places"] for c in ctrl) * 100 / total
                    and b < mean(c["bins"] for c in ctrl) * 100 / total
                    and m
                    <= mean(c["lost_difference"] for c in ctrl) * 100 / total + 0.1
                    for ctrl in controls
                )
                print(method, *(f"{x:.4f}" for x in (p, b, m, worst, o)), ok)
                outcomes.setdefault(method, []).append((p, b, m, worst, o, ok))
    print("Transfer safeguards | cost and safeguards | range of size vs full %")
    for method, series in transfers.items():
        costs = [r * 100 for ok, r in series if r is not None]
        if costs:
            print(
                method,
                sum(ok for ok, r in series),
                sum(ok and r <= 2 / 3 for ok, r in series),
                f"{min(costs):.2f}",
                f"{max(costs):.2f}",
            )
    print(
        "Across 6 groups | mean place / bins / mass % | max mass % | outside % | passing groups | sign disagreements (held or centered)"
    )
    for k, v in outcomes.items():
        p, b, m, w, o, ok = zip(*v, strict=True)
        print(
            k,
            *(f"{x:.5f}" for x in (mean(p), mean(b), mean(m), max(w), mean(o))),
            sum(ok),
            sum(conflict[k]) if k in conflict else "-",
        )


if __name__ == "__main__":
    verify()
