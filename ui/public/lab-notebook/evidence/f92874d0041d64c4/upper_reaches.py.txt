"""Verify Willamette reach identities, forecast archive and extension clocks."""

from math import ceil, isclose
from pathlib import Path
from statistics import fmean
import sys

HERE = Path(__file__).resolve().parent
GULF = HERE.parent / "gulf_river_20261227"
RIVER = HERE.parent / "river_forcing_20261227"
sys.path[:0] = [str(GULF), str(RIVER)]
from gulf_products import FT3, H, NWPS, checked, distance, point, read, save, series
from gulf_members import CURRENT, extract, source
import travel

LINKS = {"SLMO3": "23791093", "MCMO3": "23796627"}
IDS = {"SLMO3": "14191000", "MCMO3": "14194150", "NEBO3": "14197900"}
RIVERS = {"SLMO3": "Willamette River", "MCMO3": "South Yamhill River", "NEBO3": "Willamette River"}
STEP = 6*H


def path_check(links):
    salem = LINKS["SLMO3"]
    branches = []
    for mode, other in (("upstream", "downstream"), ("downstream", "upstream")):
        for route in links[salem]["route"][mode]:
            if int(route["streamOrder"]) < 7:
                continue
            rid = route["reachId"]
            neighbor = links[rid]
            assert neighbor["reachId"] == rid
            back, = [x for x in neighbor["route"][other] if x["reachId"] == salem]
            assert neighbor["name"] == "Willamette River"
            branches.append(dict(direction=mode, rid=rid, name=neighbor["name"],
                                 order=route["streamOrder"], back=back["streamOrder"]))
    assert {b["direction"] for b in branches if int(b["back"]) >= 7} == {"upstream", "downstream"}
    return branches


def coverage(data, drivers):
    assert data["station"] == "USGS 14197900" and len(data["starts"]) == 10
    rows = []
    for row in data["starts"]:
        origin = row["origin"]
        # One conservative ensemble for both bulletin-age rules.
        cycle = (origin - 18*H)//STEP*STEP
        first = {}
        stop = max(t for t, *_ in row["pairs"])
        assert stop <= data["cutoff"] and stop <= row["published"]+14*24*H
        for age in (1, 6):
            first[str(age)] = {}
            for lid, lag in travel.LAGS.items():
                _, curve = travel.select(drivers, lid, origin, age)
                edge = curve[-1][0]
                assert (edge-cycle) % STEP == 0 and cycle < edge < stop-lag
                first[str(age)][lid] = edge
        low = min(t for a in first.values() for t in a.values())
        high = ceil((stop-min(travel.LAGS.values()))/STEP)*STEP
        assert cycle+STEP <= low < high <= cycle+720*H
        rows.append(dict(origin=origin, cycle=cycle, start=low, end=high, last=first))
    return rows


def products(folder):
    receipts = checked(folder, "fetch.jsonl")
    routes, gauges, streams = {}, {}, {}
    for name, receipt in receipts.items():
        x = read(folder/name)
        k = name.split(".")[0]
        if k in IDS:
            assert receipt["url"] == NWPS + "gauges/" + k
            assert x["lid"] == k and x["name"].startswith(RIVERS[k]+" ")
            gauges[k] = {key: x[key] for key in ("usgsId", "reachId", "name", "latitude", "longitude")}
        elif k.isdigit():
            assert receipt["url"] == NWPS + "reaches/" + k and k == x["reachId"]
            routes[k] = x
    branches = path_check(routes)
    assert not gauges["NEBO3"]["usgsId"]
    for lid, rid in LINKS.items():
        assert gauges[lid]["usgsId"] == IDS[lid] and gauges[lid]["reachId"] == rid
        name = rid+"-long_range.json"
        assert receipts[name]["url"] == NWPS + "reaches/"+rid+"/streamflow?series=long_range"
        dataset = read(folder/name)
        reach = dataset["reach"]
        assert all(reach[k] == routes[rid][k] for k in ("reachId", "latitude", "longitude", "name"))
        assert reach["name"] == RIVERS[lid] or (lid == "SLMO3" and not reach["name"] and branches)
        parts = {k: series(v, receipts[name]["retrieved"]) for k, v in dataset["longRange"].items()}
        assert set(parts) == {"mean", "member1", "member2", "member3", "member4"}
        for r in parts.values():
            assert r["eligible"] and r["reference"] == CURRENT and not r["negative"]
            assert r["times"] == [CURRENT+i*STEP for i in range(1, 121)]
        diffs = [abs(q - fmean(parts[f"member{j}"]["values"][i] for j in range(1, 5)))
                 for i, q in enumerate(parts["mean"]["values"])]
        assert max(diffs) < 1
        streams[rid] = dict(distance_m=round(distance(point(reach), point(gauges[lid]))), series=parts)
    return dict(receipts=receipts, stations=gauges, networks=routes, branches=branches, streams=streams)


def archive(folder):
    import h5py
    from nwm_parts import HEAD

    refs = checked(folder, "fetch.jsonl")
    previous = read(GULF / "archive.json")
    assert refs == previous["receipts"]
    members = {}
    for hour in (12, 336, 720):
        for member in range(1, 5):
            name, url = source(CURRENT, member, hour)
            available = previous["samples"][name]["available"]
            assert refs[name]["url"] == url and CURRENT <= available < CURRENT+hour*H
            values = extract(folder/name, CURRENT, member, hour, LINKS.values())
            with h5py.File(folder/name) as f:
                ids = f["feature_id"]
                for i in range(ids.id.get_num_chunks()):
                    part = ids.id.get_chunk_info(i)
                    assert part.byte_offset+part.size <= HEAD
                flow = f["streamflow"]
                parts = {flow.id.get_chunk_info(x["index"]//flow.chunks[0]).chunk_offset[0] for x in values.values()}
                offset, = parts
                assert all(offset <= x["index"] < offset+flow.chunks[0] for x in values.values())
            members[name] = dict(available=available, offset=offset, flows=values)
    return members


def agreement(data):
    results = []
    for rid, reach in data["streams"].items():
        for lead in (12, 336, 720):
            forecast = {}
            for m in range(1, 5):
                name, _ = source(CURRENT, m, lead)
                forecast[f"member{m}"] = data["samples"][name]["flows"][rid]["cms"] / FT3
            forecast["mean"] = fmean(forecast.values())
            for key, value in forecast.items():
                published = reach["series"][key]["values"][lead//6-1]
                results.append(dict(rid=rid, lead=lead, key=key, absolute_cfs=abs(value-published),
                                    passed=isclose(value, published, abs_tol=1., rel_tol=1.e-4)))
    return results


def plan():
    return coverage(read(RIVER/"newberg.json"), read(RIVER/"drivers.json"))


if __name__ == "__main__":
    path = HERE/"sources.json"
    if len(sys.argv) == 3:
        survey = products(Path(sys.argv[1]))
        survey.update(samples=archive(Path(sys.argv[2])), timing=plan())
        survey["comparisons"] = agreement(survey)
        save(path, survey)
    info = read(path)
    assert path_check(info["networks"]) == info["branches"]
    assert agreement(info) == info["comparisons"] and info["timing"] == plan()
    print(info["branches"])
    print({rid: g["distance_m"] for rid, g in info["streams"].items()})
    print(len(info["comparisons"]), max(q["absolute_cfs"] for q in info["comparisons"]),
          all(q["passed"] for q in info["comparisons"]))
    print(len(info["timing"]), sum(((s["end"]-s["start"])//STEP+1)*4 for s in info["timing"]))
