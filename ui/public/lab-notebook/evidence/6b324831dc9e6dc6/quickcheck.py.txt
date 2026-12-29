"""Recompute conservation, paired summaries and decision gates from public evidence."""

import json
from hashlib import sha256
from math import isclose
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent


def digest(name):
    return sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def report(name):
    key = name + ".sha256"
    for line in (ROOT / key).read_text().splitlines():
        expected, p = line.split("  ")
        assert Path(p).name == p and expected == digest(p), p
    r = json.loads((ROOT / (name + ".json")).read_bytes())
    assert digest(key) == r["identity"]
    return r


def checkledger():
    g = report("geometry")
    assert len(g["dates"]) == 6 and len(g["channels"]) == 10
    assert [k for k in g["channels"] if g["axes"][str(k)]["seasonal"]] == [296, 301]
    for row in g["dates"].values():
        assert not row["sign_flips"] and row["closure_relative"] < 1e-6
        assert row["closure_peak_m3"] < 1e-7
        assert (
            max(
                row["max_initial_difference_m3"],
                row["max_net_difference_m3_s"],
                row["max_daily_difference_m3"],
            )
            == 0
        )
        for block in row["allocation"].values():
            assert min(block["minimum_mobile_m3"]) > 0
    print(
        "Geometry: six water histories, identical earlier summaries, 296 and 301 only."
    )
    return g


def checkpulse():
    q = report("pulse")
    r = report("moving")
    assert len(q["series"]) == len(r["series"]) == 6
    for arm, s in q["summary"].items():
        row = [b[arm] for b in q["series"].values()]
        assert s["median_distance_s"] == median(w["cumulative_distance_s"] for w in row)
        assert s["controls_pass"] == sum(
            w["passes"] and w["coarse_passes"] for w in row
        )
        assert s["distance_wins"]["bulk"] == sum(
            b[arm]["cumulative_distance_s"] < b["bulk"]["cumulative_distance_s"]
            for b in q["series"].values()
        )
        assert s["both_probes_match"] == sum(
            len(w["probes"]) == 2 and all(v["match"] for v in w["probes"].values())
            for w in row
        )
    assert q["summary"]["symmetric"]["distance_wins"]["equal_symmetric"] == 1
    for arm, s in r["summary"].items():
        row = [b[arm] for b in r["series"].values()]
        assert s["median_distance_s"] == median(w["distance_s"] for w in row)
        assert (
            s["controls_pass"]
            == sum(
                w["passes"] and w["coarse_pass"] and abs(w["grid_difference_s"]) < 0.01
                for w in row
            )
            == 6
        )
        assert s["wins"]["bulk"] == sum(
            b[arm]["distance_s"] < q["series"][k]["bulk"]["cumulative_distance_s"]
            for k, b in r["series"].items()
        )
        assert s["wins"]["steady"] == sum(
            b[arm]["distance_s"] < b["steady"]["distance_s"]
            for b in r["series"].values()
        )
    for arms in r["segments3400"].values():
        assert all(
            z["passes"] and z["coarse_pass"] and abs(z["grid_difference_s"]) < 0.01
            for z in arms.values()
        )
    print(
        "Laboratory: six paired pulses, both shorter segments, adverse arms retained."
    )
    print(
        "Bulk, symmetric static, moving-law static median distance (s):",
        q["summary"]["bulk"]["median_distance_s"],
        q["summary"]["equal_symmetric"]["median_distance_s"],
        r["summary"]["steady"]["median_distance_s"],
    )


def checkfield(key, g):
    p = report(key)
    assert not p["failed"] and p["date_order"] == list(g["dates"])
    worst = unity = negative = total = 0
    for c, arms in p["dates"].items():
        sec = g["dates"][c]["hours"] * 3600
        assert len(arms) == 11
        for trials in arms.values():
            assert len(trials) == 3
            for rec in trials:
                assert rec["passed"] and rec["supply_difference_m3"] <= 1e-4
                total += 1
                supply = rec["supply_m3"]
                exits = rec["exits_m3"]
                left = rec["retained_m3"]
                assert len(supply) == len(left) == 6 and len(exits) == 5
                assert min(min(z) for z in exits) >= -1e-7
                worst = max(
                    worst,
                    max(
                        abs(sum(row[j] for row in exits) + left[j] - w) / w
                        for j, w in enumerate(supply)
                    ),
                )
                unity = max(unity, rec["partition"])
                negative = max(negative, rec["negative_fraction"])
                assert max(worst, unity, negative) < 1e-6
                for label, a, b in (
                    ("sac_don", (2, 3), (1, 2)),
                    ("don_sac", (0, 1), (3, 4)),
                ):
                    volume = sum(exits[i][j] for i in a for j in b)
                    age = (
                        sum(
                            exits[i][j] * rec["mean_exit_h"][i][j] for i in a for j in b
                        )
                        / volume
                    )
                    assert isclose(
                        volume / sec, rec["metrics"][label + "_m3_s"], abs_tol=1e-11
                    )
                    assert isclose(age, rec["metrics"][label + "_h"], abs_tol=1e-10)
        if key == "residence":
            assert arms["plain"][0]["old_worst_pair_m3_s"] < 1e-5
        else:
            assert (
                max(
                    y["previous_exits_difference_m3"]
                    for tag in ("plain", "extreme")
                    for y in arms[tag][:2]
                )
                < 1e-5
            )
    for name, columns in p["paired"].items():
        mode, _, ref = name.partition("_vs_")
        ref = ref or "plain"
        for k, row in columns.items():
            shifts = []
            raw = []
            high = []
            low = []
            for c in p["date_order"]:
                a = p["dates"][c][mode]
                b = p["dates"][c][ref]
                x, y = (a[r]["metrics"][k] - b[r]["metrics"][k] for r in (1, 2))
                low.append(x)
                high.append(y)
                shifts.append(abs(y - x))
                raw.append(abs(b[2]["metrics"][k] - b[1]["metrics"][k]))
            assert high == row["fine_by_date"]
            assert median(high) == row["fine"] and median(low) == row["coarse"]
            assert (
                median(shifts) == row["effect_change"]
                and median(raw) == row["base_change"]
            )
            side = 1 if median(high) > 0 else -1
            qualified = (
                sum(x * side > 0 and y * side > 0 for x, y in zip(low, high)) >= 5
            )
            assert (qualified and abs(median(high)) > median(shifts)) == row["robust"]
            if key == "shoal":
                support = [
                    i
                    for i, c in enumerate(p["date_order"])
                    if p["support"][c]["above_range_states"] == 0
                ]
                assert median(high[i] for i in support) == row["supported_fine_median"]
                ok = all(
                    low[i] * median(high) > 0 and high[i] * median(high) > 0
                    for i in support
                )
                assert (
                    row["robust"] and ok and abs(median(high)) > median(raw)
                ) == row["passes"]
    print(
        key,
        total,
        "routings. Maximum relative label closure, partition error, negative fraction:",
        worst,
        unity,
        negative,
    )
    if key == "shoal":
        assert p["complete_dates"] == p["date_order"][:-1]
        print(
            "Truncated upper survey:",
            p["support"]["nov19"]["above_range_states"],
            "of",
            p["support"]["nov19"]["states"],
            "states on last issue.",
        )
        for k in ("shelf", "positive", "strong", "water"):
            print(
                k,
                "median Sacramento to Donlon age change (h)",
                p["paired"][k]["sac_don_h"]["fine"],
            )
    assert total == 198


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    g = checkledger()
    checkpulse()
    for key in ("residence", "shoal"):
        checkfield(key, g)
    print("Public evidence checks passed.")
