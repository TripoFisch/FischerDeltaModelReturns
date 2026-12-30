"""Locked transfer on new Sentinel-2 dates. No parameters from later imagery."""

from datetime import datetime, timezone
import sys
from collections import Counter
import numpy as np
from scipy.ndimage import binary_propagation
from inputs import PRIVATE, HERE, OLD, read, digest, emit
from pixels import cases, selected, locked
from placement import eval_scene, summarize, compare
from channel_grid import Placement
from activation import train, propose
from borrow import hypotheses, area_reference
from scipy.ndimage import distance_transform_edt
from measure import KEYS, describe

PRIMARY = "contact1"
PROBES = (
    "terrain",
    "static",
    "reference",
    "stage",
    "contact",
    "combined",
    "graph",
    "graph_flow",
    PRIMARY,
    "limited",
)


def freeze():
    path = HERE / "lock.json"
    if not path.exists():
        assert "freeze" in sys.argv
        rows = read(HERE / "dates.json")
        ids = [
            rows["observations"][d]["source"]
            for d in rows["selected"]
            if d[:4] >= "2020"
        ]
        assert len(ids) == 15
        assert not any(list(PRIVATE.glob(i + "-*.npz")) for i in ids)
        paths = {
            p.name: digest(p)
            for p in HERE.iterdir()
            if p.suffix in (".md", ".py", ".json") and p.name != "README.md"
        }
        payload = dict(
            frozen=datetime.now(timezone.utc).isoformat(),
            files=paths,
            later="2020-2023",
            training="through 2019",
            targets=ids,
            primary=PRIMARY,
            prior=digest(OLD / "checks.json"),
        )
        emit(payload, "lock")
    locked("later")
    info = read(path)
    assert info["prior"] == digest(OLD / "checks.json")
    assert info["targets"] == [item["id"] for item in selected("later").values()]
    assert info["primary"] == PRIMARY


def alternatives(site, state, archive, area, distance, cut, day, r):
    base, widths, flags = site.models(day, r)
    labels = propose(state, r, site, base)
    extra = hypotheses(state, r, base, labels, area, site.scene.masks, cut, distance)
    maps = {**base, **labels, **extra}
    assert all(
        np.array_equal(maps[k], v)
        for src in (base, labels, extra)
        for k, v in src.items()
    )
    valid = site.scene.masks["reach"]
    travel = valid & (maps["graph"] | maps["clipped"])
    diagonal = binary_propagation(
        travel & maps["clipped"], np.ones((3, 3), bool), mask=travel
    )
    maps["eight"] = np.where(valid, diagonal & maps["graph"], maps["contact"])
    assert not np.any(maps["graph_water"] & ~maps["eight"])
    assert max(archive) < "2020" and day[:4] >= "2020"
    return maps, widths, flags


def contrasts(native):
    samples = {}
    for region in ("reach", "lower"):
        for op in ("green_nir", "green_swir"):
            records = samples[region + "_" + op] = {}
            for arm in (PRIMARY, "graph_flow", "limited", "stage"):
                result = records[arm] = {}
                for key in ("terrain", "contact", "static"):
                    changes = {
                        d: sum(obs[op][region][key][2:]) - sum(obs[op][region][arm][2:])
                        for d, obs in native.items()
                    }
                    best = max(changes, key=changes.get)
                    result[key] = dict(
                        total=sum(changes.values()),
                        without_best=sum(changes.values()) - changes[best],
                        best=best,
                        won=sum(v > 0 for v in changes.values()),
                        lost=sum(v < 0 for v in changes.values()),
                        tied=sum(v == 0 for v in changes.values()),
                    )
    return samples


def assess(rows, delta, context):
    store = {"native": {}, "coarse": {}}
    diagnostics = {}
    for d, r in sorted(rows.items()):
        maps, widths, flags = alternatives(
            *context, d, dict(r, stage=r["stage"] + delta)
        )
        if not delta:
            store["coarse"][d] = eval_scene(maps, r, context[0].scene.masks, True)
        else:
            maps = {k: maps[k] for k in PROBES}
        store["native"][d] = eval_scene(maps, r, context[0].scene.masks)
        diagnostics[d] = dict(
            widths=widths,
            extrapolated=flags,
            stage=r["stage"],
            flow=r["discharge"],
            counts={
                region + "_" + op: {
                    k: store["native"][d][op][region][k] for k in PROBES
                }
                for region in ("reach", "lower")
                for op in ("green_nir", "green_swir")
            },
        )
    if delta:
        del store["coarse"]
    aggregate = summarize(rows, store)
    summary = contrasts(store["native"])
    approved = compare(aggregate)
    final = {
        k: all(
            v[k]["contact"]["without_best"] > 0 and v[k]["contact"]["total"] > 0
            for v in summary.values()
        )
        for k in ("contact1", "graph_flow", "limited", "stage")
    }
    eligible = (
        len(rows) >= 8
        and len({d[:4] for d in rows}) >= 2
        and all(aggregate.get(k, {}).get("n", 0) >= 2 for k in ("moderate", "broad"))
    )
    decisions = [k for k in final if final[k] and k in approved and eligible]
    if delta:
        for key, g in aggregate.items():
            g["scores"] = {
                name: value
                for name, value in g["scores"].items()
                if name
                in (
                    "native_reach_green_nir",
                    "native_lower_green_nir",
                    "native_reach_green_swir",
                    "native_lower_green_swir",
                )
            }
    return dict(
        dates=diagnostics if not delta else None,
        tests=summary,
        groups=aggregate,
        passes=approved,
        earlier_contact=final,
        n=eligible,
        accepted=decisions,
    )


def run():
    freeze()
    later = cases("later")
    earlier = cases("first")
    assert not set(earlier) & set(later)
    info = dict(
        source=digest(HERE / "lock.json"),
        support=digest(HERE / "later-images.json"),
        columns=KEYS,
        earlier=sorted(earlier),
        dates=describe(later),
        primary=PRIMARY,
    )
    if not later:
        return info
    site = Placement()
    state = train(site, earlier, "none")
    area = area_reference("none", site.scene.masks["reach"])
    distance = distance_transform_edt(site.hydro < 0.5)
    cut = max(r["stage"] for r in earlier.values() if r["discharge"] < 50.0)
    context = site, state, earlier, area, distance, cut
    info["shifts"] = {str(d): assess(later, d, context) for d in (0.0, -0.12, 0.12)}
    return info


if __name__ == "__main__":
    if "freeze" in sys.argv:
        freeze()
        print(digest(HERE / "lock.json"))
    else:
        summary = run()
        print(
            len(summary["dates"]),
            dict(Counter(r["band"] for r in summary["dates"].values())),
        )
        for mode, v in summary.get("shifts", {}).items():
            print(mode, v["passes"], v["earlier_contact"], v["accepted"])
            if mode == "0.0":
                for group, r in v["groups"].items():
                    for zone in ("reach", "lower"):
                        m = r["scores"]["native_" + zone + "_green_nir"]
                        print(
                            group,
                            zone,
                            m[PRIMARY]["counts"][:2],
                            {k: s["wrong"] for k, s in m.items() if k in PROBES},
                        )
        emit(summary, "transfer")
