"""Reproduce wind direction and lead checks without private observations."""

import hashlib
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
AIR = HERE.parent / "delta_marine_air_20261230/sources.json"
CFG = HERE.parents[2] / "regions/sf-bay-delta/dsm2.toml"
CODES = ("KSAC", "KSCK", "KSUU", "SFXC1")
BANDS = ("day_1", "days_2_7", "days_8_14")


def reduce_item(r, name):
    rows = [
        r["windows"][x]
        for x in (BANDS if name == "all" else [name])
        if r["windows"][x]["n"]
    ]
    if not rows:
        return None
    n = sum(x["n"] for x in rows)
    stats = [
        [sum(x["sum"][j][k] for x in rows) / n for k in range(3)] for j in range(3)
    ]
    for error, angle, wrong in stats:
        assert 0 <= error <= 2 and 0 <= angle <= 180 and 0 <= wrong <= 1
    return {"n": n, "stats": stats}


def average(items):
    rows = [v for v in items if v]
    return (
        {
            "n": sum(v["n"] for v in rows),
            "stats": [
                [mean(v["stats"][j][k] for v in rows) for k in range(3)]
                for j in range(3)
            ],
        }
        if rows
        else None
    )


def win(v):
    return bool(v and v["stats"][0][0] < min(v["stats"][j][0] for j in (1, 2)))


def summarize(cases, key):
    table = {
        d: {s: item["receipts"][key] for s, item in v.items()} for d, v in cases.items()
    }
    for row in table.values():
        assert tuple(row) == CODES
        for reading in row.values():
            assert (
                sum(x["n"] for x in reading["windows"].values())
                == sum(reading["reports"].values())
                <= 112
            )
            assert (reading["max_offset_s"] or 0) <= int(key.split("-")[0])
    daily = {
        name: {
            d: average(reduce_item(a, name) for a in group.values())
            for d, group in table.items()
        }
        for name in ("all", *BANDS)
    }
    totals = {name: average(v.values()) for name, v in daily.items()}
    stations = {
        s: average(reduce_item(group[s], "all") for group in table.values())
        for s in CODES
    }
    eligible = [
        s
        for s in stations
        if sum(
            (reduce_item(group[s], "all") or {"n": 0})["n"] >= 50
            for group in table.values()
        )
        >= 5
    ]
    qualified = [s for s in eligible if win(stations[s])]
    omissions = {
        k: average(v for d, v in daily["all"].items() if d != k) for k in table
    }
    guards = {
        "overall": win(totals["all"]),
        "starts": sum(win(v) for v in daily["all"].values()) >= 5,
        "stations": len(qualified) >= 3 and "SFXC1" in qualified,
        "lead": win(totals["days_2_7"]) and win(totals["days_8_14"]),
        "omissions": all(win(v) for v in omissions.values()),
    }
    return {
        "passes": all(guards.values()),
        "criteria": guards,
        "eligible": eligible,
        "qualified": qualified,
        "totals": totals,
        "days": daily["all"],
        "stations": stations,
        "omissions": omissions,
    }


def inspect(folder):
    raw = json.loads((folder / "windfield.json").read_bytes())
    assert raw["fields"] == ["cosine_loss", "angle_deg", "opposed"]
    assert raw["methods"] == ["local", "center", "midpoint"]
    assert raw["archive"] == json.loads((HERE / "density.json").read_bytes())["archive"]
    assert hashlib.sha256(AIR.read_bytes()).hexdigest() == raw["weather"]
    assert hashlib.sha256(CFG.read_bytes()).hexdigest() == raw["config"]
    assert (
        len(raw["cases"]) == 7
        and raw["cases"].keys() == json.loads(AIR.read_bytes()).keys()
    )
    return {
        key: summarize(raw["cases"], key)
        for key in ("1800-2", "900-2", "1800-0.1", "900-0.1")
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    checked = inspect(HERE)
    assert checked == json.loads((HERE / "windfield-checks.json").read_bytes())
    print("air", {k: v["passes"] for k, v in checked.items()})
