"""Ceilings on retained visible water with frozen, dated optical inputs."""

from datetime import date
from scipy.ndimage import distance_transform_edt
import numpy as np
from inputs import HERE, emit, digest, read
from channel_grid import Placement, phase
from pixels import cases
from activation import train, propose
from borrow import hypotheses, area_reference
from transfer import PRIMARY
from measure import combine, counts
from geometry216 import masks, geometry, relief

SENSORS = ("green_nir", "green_swir")
ZONES = ("reach", "lower")


def previous(day, history):
    earlier = [d for d in history if d < day and d[:4] == day[:4]]
    if not earlier:
        return None
    age = (date.fromisoformat(day) - date.fromisoformat(max(earlier))).days
    return max(earlier) if age <= 30 else None


def context():
    site = Placement()
    data = cases("first")
    evidence = read(HERE / "borrow.json")["dates"]
    new = read(HERE / "transfer.json")["shifts"]["0.0"]["dates"]
    zones = site.scene.masks
    distance = distance_transform_edt(site.hydro < 0.5)
    for omit in sorted({d[:4] for d in data}) + ["none"]:
        trainset = {d: r for d, r in data.items() if d[:4] != omit}
        state = train(site, trainset, omit)
        reference = area_reference(omit, zones["reach"])
        cutoff = max(i["stage"] for i in trainset.values() if i["discharge"] < 50.0)
        dataset = cases("later") if omit == "none" else data
        for d, row in sorted(dataset.items()):
            if omit != "none" and d[:4] != omit:
                continue
            base, _, _ = site.models(d, row)
            suggested = propose(state, row, site, base)
            primary = hypotheses(
                state, row, base, suggested, reference, zones, cutoff, distance
            )[PRIMARY]
            clear, wet = row["labels"]["green_nir"]
            for key in ZONES:
                matched = (
                    new[d]["counts"][key + "_green_nir"][PRIMARY]
                    if omit == "none"
                    else evidence[d][key][PRIMARY]
                )
                assert counts(clear & zones[key], wet, primary) == matched
            yield d, row, primary, zones


def summarize(results):
    totals = {}
    for tag, op in [
        ("first", lambda d: d[:4] < "2020"),
        ("later", lambda d: d[:4] >= "2020"),
    ]:
        rows = {d: r for d, r in results.items() if op(d)}
        assert len(rows) == 13
        active = [d for d, r in rows.items() if r["eligible"]]
        rec = totals[tag] = dict(
            total=len(rows),
            active=active,
            unsupported=sum(r["prior"] is None for r in rows.values()),
        )
        for sensor in SENSORS:
            for zone in ZONES:
                scope = zone + "_" + sensor
                data = rec[scope] = {}
                for method in next(iter(rows.values()))[scope]:
                    totals_arm = combine(i[scope][method] for i in rows.values())
                    changes = {
                        day: sum(i[scope]["now"][2:]) - sum(i[scope][method][2:])
                        for day, i in rows.items()
                    }
                    best = max(changes, key=changes.get)
                    worst = min(changes, key=changes.get)
                    data[method] = dict(
                        totals_arm,
                        gain=sum(changes.values()),
                        without_best=sum(changes.values()) - changes[best],
                        best=best,
                        worst=worst,
                        won=sum(v > 0 for v in changes.values()),
                        lost=sum(v < 0 for v in changes.values()),
                    )
    return totals


def run():
    assert (
        previous("2019-05-01", ["2019-04-01", "2019-05-01", "2019-05-02"])
        == "2019-04-01"
    )
    assert previous("2019-05-02", ["2019-04-01"]) is None
    assert previous("2019-01-01", ["2018-12-31"]) is None
    z = relief()["median"]
    _, m = masks()
    sill, core, _ = geometry(z, m)
    marsh = phase(m["marsh"]) > 2
    archive = {}
    results = {}
    for d, row, now, zones in context():
        p = previous(d, archive)
        h = row["stage"]
        hp = archive[p]["stage"] if p else None
        eligible = p is not None and hp > h
        day = results[d] = dict(prior=p, stage=h, earlier_stage=hp, eligible=eligible)
        if eligible:
            # Only depressions formerly connected by a pass that has now emerged.
            former = (sill < hp) & ~core
            trapped = former & (sill >= h) & (sill > z)
            assert not (trapped & m["barrier"]).any()
            pool = phase(trapped) > 2
            day["upper_storage_m3"] = float((sill[trapped] - z[trapped]).sum() * 100.0)
            assert day["upper_storage_m3"] <= float(((hp - z[former]) * 100.0).sum())
        for sensor in SENSORS:
            valid, wet = row["labels"][sensor]
            offer = np.zeros_like(now)
            enclosed = np.zeros_like(now)
            if eligible:
                seen, water = archive[p]["labels"][sensor]
                offer = seen & water
                enclosed = offer & pool
            options = {
                "now": now,
                "all": now | offer,
                "marsh": now | (offer & marsh),
                "enclosed": now | enclosed,
            }
            for region in ZONES:
                metrics = day[region + "_" + sensor] = {
                    k: counts(valid & zones[region], wet, v) for k, v in options.items()
                }
                assert all(
                    k[2] >= metrics["now"][2] and k[3] <= metrics["now"][3]
                    for k in metrics.values()
                )
        archive[d] = row
    return dict(
        dates=results,
        totals=summarize(results),
        reference=digest(HERE / "transfer.json"),
    )


if __name__ == "__main__":
    receipt = run()
    for k, v in receipt["totals"].items():
        print(k, v["unsupported"], v["active"])
        for scope in ["reach_green_nir", "reach_green_swir", "lower_green_nir"]:
            for method, j in v[scope].items():
                print(
                    scope,
                    method,
                    j["counts"],
                    j["gain"],
                    j["without_best"],
                    j["best"],
                    j["worst"],
                )
    for d, i in receipt["dates"].items():
        if i["eligible"]:
            print(
                d,
                round(i["stage"], 2),
                round(i["earlier_stage"], 2),
                round(i["upper_storage_m3"]),
                i["reach_green_nir"],
            )
    emit(receipt, "retention")
