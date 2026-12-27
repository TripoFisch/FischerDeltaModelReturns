"""Test heat transport assumptions under observed forcing. Never an issued forecast."""

import argparse
import math
from bisect import bisect_right
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import humboldt_water as src
from intake_columbia import H, checked, instant, read, save, utc


def coops_air(page, url, hourly):
    q = parse_qs(urlsplit(url).query)
    assert q["station"] == [src.NORTH] and q["product"] == ["air_temperature"]
    assert q["time_zone"] == ["gmt"] and q["units"] == ["metric"]
    assert q.get("interval") == (["h"] if hourly else None)
    if "error" in page:
        assert page["error"]["message"].startswith("No data was found")
        return {}, {"empty_product": 1}
    assert page["metadata"]["id"] == src.NORTH
    seen = set()
    data, skip = {}, Counter()
    for r in page["data"]:
        t = instant(r["t"] + "+00:00")
        assert t not in seen
        seen.add(t)
        if t % H:
            continue
        if r.get("f") != "0,0,0" or not r.get("v"):
            skip["flagged_or_empty"] += 1
            continue
        v = float(r["v"])
        assert -60 <= v <= 60
        data[t] = v
    return data, dict(skip)


def drivers(folder, refs):
    values = {k: {} for k in ("water", "air")}
    counts = {}
    for m, start, end in src.months():
        counts[m] = {}
        for key, all_values in values.items():
            for hourly in (True, False):
                file = f"north-{key}-{m}-" + ("h" if hourly else "6") + ".json"
                url = refs[file]["url"]
                page = read(folder / file)
                if key == "water":
                    data, skip = src.coops(page, src.NORTH, url, hourly)
                else:
                    data, skip = coops_air(page, url, hourly)
                if "error" not in page:
                    break
            assert all(start <= t < end for t in data)
            counts[m][key] = dict(usable=len(data), excluded=skip, file=file)
            all_values.update(data)
    return values, counts


def exchange(times, water, air):
    # The two independent restorations contribute to a single linear heat budget.
    gain = -math.expm1(-(1 / 24 + 1 / 48))
    last_water = last_air = state = start = None
    result = {}
    for t in times:
        if t in water:
            last_water = t
        if t in air:
            last_air = t
        if last_water is None or last_air is None or t - min(last_water, last_air) > 6 * H:
            state = None
            continue
        if state is None:
            start = t
            state = water[last_water]
        else:
            target = (2 * water[last_water] + air[last_air]) / 3
            state += gain * (target - state)
        if t - start >= 72 * H and last_water == last_air == t:
            result[t] = state
    return result


def scores(times, values, observed):
    if not times:
        return {"hours": 0}
    delta = []
    hot = missed = false_hot = wrong = cold = high = 0
    limits = (10, 18)
    for t in times:
        y = observed[t]
        x = values[t]
        delta.append(x - y)
        wrong += bisect_right(limits, x) != bisect_right(limits, y)
        hot += y >= 18
        missed += x < 18 <= y
        false_hot += y < 18 <= x
        cold += y < 8
        high += y > 22
    n = len(times)
    absolute = sorted(map(abs, delta))
    return dict(
        hours=n,
        bias=math.fsum(delta) / n,
        mae=math.fsum(absolute) / n,
        p90=absolute[math.ceil(0.9 * n) - 1],
        wrong=wrong,
        hot=hot,
        missed=missed,
        false_hot=false_hot,
        below8=cold,
        above22=high,
    )


def acceptable(r):
    return bool(
        r["hours"]
        and r["mae"] <= 1
        and r["p90"] <= 2
        and 10 * r["wrong"] <= r["hours"]
        and (r["hot"] < 24 or 4 * r["missed"] <= r["hot"])
    )


def compare(times, water, box, observed):
    raw = [t for t in times if t in water and t in observed]
    paired = [t for t in raw if t in box]
    assert len(set(times)) == len(times)
    a = scores(paired, water, observed)
    b = scores(paired, box, observed)
    enough = len(paired) > 0 and 10 * len(paired) >= 7 * len(times)
    better = bool(
        paired
        and a["mae"] > 0
        and b["mae"] <= 0.95 * a["mae"]
        and b["p90"] <= a["p90"]
        and b["wrong"] <= a["wrong"]
    )
    return dict(
        clock_hours=len(times),
        available_water=scores(raw, water, observed),
        entrance=a,
        exchange=b,
        supported=enough,
        exchange_improves=better,
        entrance_pass=enough and acceptable(a),
        exchange_pass=enough and better and acceptable(b),
    )


def experiment(folder):
    refs = checked(folder, "fetch.jsonl")
    inventory = read(src.HERE / "inventory.json")
    assert all(refs[k] == r for k, r in inventory["receipts"].items())
    for key in ("north", "mad"):
        assert inventory["locations"][key]["allowed"]
    pos, fields = src.metadata(folder, "mad")
    observed, detail = src.series(folder, refs, "mad", "00010", pos, fields["00010"])
    assert detail == inventory["mad"]["00010"]
    values, counts = drivers(folder, refs)
    water = values["water"]
    times = range(instant("2016-03-01T00:00Z"), instant("2019-09-01T00:00Z"), H)
    box = exchange(times, water, values["air"])
    groups = {}
    for m, start, end in src.months():
        if m in ("201603", "201909"):
            continue
        name = ("early" if m < "201801" else "late") + ("_may_aug" if 5 <= int(m[4:]) <= 8 else "_other")
        ticks = range(start, end, H)
        groups.setdefault(name, []).extend(ticks)
        counts[m]["clock_hours"] = len(ticks)
        counts[m]["mad_hours"] = sum(t in observed for t in ticks)
        counts[m]["water_pairs"] = sum(t in observed and t in water for t in ticks)
        counts[m]["paired"] = sum(t in observed and t in box for t in ticks)
    summary = {k: compare(v, water, box, observed) for k, v in groups.items()}
    assert len(summary) == 4
    return dict(
        kind="observed drivers, simultaneous reconstruction",
        period=[utc(times[0]), utc(times[-1])],
        groups=summary,
        months=counts,
        advance=[
            label for label in ("entrance", "exchange") if all(r[label + "_pass"] for r in summary.values())
        ],
        receipts={k: v for k, v in refs.items() if k.startswith(("north-water-", "north-air-"))},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    result = experiment(parser.parse_args().folder)
    save(src.HERE / "heat.json", result)
    for k, v in result["groups"].items():
        print(k, v["clock_hours"], v["supported"], v["entrance"], v["exchange"])
    print(result["advance"])
