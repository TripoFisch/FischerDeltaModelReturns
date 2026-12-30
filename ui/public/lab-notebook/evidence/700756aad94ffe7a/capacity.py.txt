"""Study the actually measured individual channel sections before considering overflow."""

from pathlib import Path
from collections import defaultdict
import sys
import numpy as np

from archives import BASE, read, digest, emit
from california import FOOT, FLOW, ZERO

GRAVITY = 9.80665
PRIOR = BASE.parent / "delta_flood_onset_20261230"


def records():
    manifest = read(PRIOR / "inputs.json")["sources"]
    groups = defaultdict(lambda: dict(channels=[]))
    for name in ("height", "flow", "sections"):
        p = Path(sys.argv[2]) / "floodonset" / (name + ".json")
        assert digest(p) == manifest[name]["sha256"]
        for feature in read(p)["features"]:
            row = feature["properties"]
            t = row["time"]
            assert row["monitoring_location_id"] == "USGS-11453000"
            assert "2015" <= t[:4] <= "2023"
            group = groups[row["field_visit_id"], t]
            if name == "sections":
                group["channels"].append(row)
            else:
                assert row["approval_status"] == "Approved" and row[
                    "unit_of_measure"
                ] == ("ft" if name == "height" else "ft^3/s")
                assert name not in group
                group[name] = row
    assert len(groups) == 69 and len(set(key[0] for key in groups)) == 66
    return groups, {
        name: manifest[name]["sha256"] for name in ("height", "flow", "sections")
    }


def convert(r, h):
    assert (
        r["channel_width_unit"] == "ft"
        and r["channel_area_unit"] == "ft^2"
        and r["channel_flow_unit"] == "ft^3/s"
    )
    assert r["channel_location_distance_unit"] == "ft"
    w = FOOT * float(r["channel_width"])
    a = FOOT**2 * float(r["channel_area"])
    q = FLOW * float(r["channel_flow"])
    name = r["channel_name"].lower().strip()
    positive = min(w, a, q) > 0.0
    orientation = r["channel_location_direction"]
    signed = {"AtTheGage": 0, "Downstream": 1, "Upstream": -1, "Unknown": None}[
        orientation
    ]
    offset = (
        FOOT * float(r["channel_location_distance"]) * signed
        if signed is not None
        else None
    )
    info = dict(
        name=name,
        positive=positive,
        width=w,
        area=a,
        flow=q,
        direction=orientation,
        offset_m=offset,
        method=r["measurement_type"],
        device=r["channel_measurement_type"],
    )
    if positive:
        u = q / a
        d = a / w
        vh = u * u / (2.0 * GRAVITY)
        info.update(
            velocity=u,
            head=vh,
            energy=h + vh,
            depth=d,
            bed=h - d,
            froude=u / np.sqrt(GRAVITY * d),
        )
    return info


def components():
    groups, proof = records()
    cases = {}
    for (visit, t), record in sorted(groups.items(), key=lambda kv: kv[0][1]):
        assert t not in cases
        q = float(record["flow"]["value"]) * FLOW
        h = float(record["height"]["value"]) * FOOT + ZERO
        parts = record["channels"]
        assert (
            1 <= len(parts) <= 2
            and len(set(r["measurement_number"] for r in parts)) == 1
        )
        primary = {"main", "channel 2 bridge", "yolo bypass 11453000"}
        other = {"overflow", "road", "rd 22", "road 22 flow", "bypass channel on road"}
        rows = [convert(r, h) for r in parts]
        if len(rows) == 2:
            assert all(r["positive"] for r in rows)
            assert (
                sum(r["name"] in primary for r in rows)
                == sum(r["name"] in other for r in rows)
                == 1
            )
            rows.sort(key=lambda r: r["name"] in other)
            assert abs(sum(r["flow"] for r in rows) - q) <= 0.02 * q
        main = rows[0]
        cases[t] = dict(
            discharge=q,
            stage=h,
            visit=visit,
            id=parts[0]["measurement_number"],
            quality=record["flow"]["measurement_rated"],
            positive=q > 0 and main["positive"],
            main=main,
            spill=rows[1] if len(rows) > 1 else None,
        )
    return cases, proof


def summarize(cases):
    single = [r for r in cases if r["spill"] is None]
    paired = [r for r in cases if r["spill"] is not None]
    out = dict(
        singles=len(single),
        parallel=len(paired),
        branches=len({r["visit"] for r in paired}),
        independent=len({r["visit"] for r in cases}),
        groups={},
    )
    if not single or not paired:
        return out

    def profile(rows):
        selected = [r["main"] for r in rows]
        result = {
            k: np.percentile([r[k] for r in selected], [0, 25, 50, 75, 100]).tolist()
            for k in ("width", "depth", "bed", "velocity", "froude", "head")
        }
        result.update(
            n=len(selected),
            subcritical=sum(int(r["froude"] < 1) for r in selected),
            submerged=sum(int(r["bed"] < 3.89) for r in selected),
        )
        return result

    out["ordinary"] = profile(single)
    out["parallel_main"] = profile(paired)
    for key, fn in [
        ("discharge", lambda r: r["discharge"]),
        ("stage", lambda r: r["stage"]),
        ("energy", lambda r: r["main"]["energy"]),
    ]:
        last = max(fn(r) for r in single)
        first = min(fn(r) for r in paired)
        out[key] = dict(last=last, first=first, gap=first - last)
    labels = {r["main"]["method"] for r in single}
    for kind in sorted(labels):
        out["groups"][kind] = profile(
            [r for r in single if r["main"]["method"] == kind]
        )
    for lo, hi in [(-1e5, 0.0), (0.0, 100.0), (100.0, 1e5)]:
        rows = [
            r
            for r in single
            if r["main"]["offset_m"] is not None and lo < r["main"]["offset_m"] <= hi
        ]
        if rows:
            out["groups"][str(hi) + "m"] = profile(rows)
    out["meets"] = bool(
        len(single) >= 4
        and out["branches"] >= 2
        and all(out[k]["gap"] > 0 for k in ("stage", "discharge", "energy"))
    )
    return out


def run():
    data, src = components()
    result = dict(
        source=src,
        groups={},
        analysis={},
        counts={
            "visits": len(set(r["visit"] for r in data.values())),
            "times": len(data),
        },
    )
    for name, selector in [
        ("training", lambda t: t[:4] < "2020"),
        ("later", lambda t: t[:4] >= "2020"),
    ]:
        selected = [r for t, r in data.items() if selector(t) and r["positive"]]
        group = result["groups"][name] = {}
        group["all"] = summarize(selected)
        group["fair"] = summarize(
            [r for r in selected if r["quality"] in ("Fair", "Good", "Excellent")]
        )

        def local(r):
            v = r["main"]["offset_m"]
            return (
                v is not None
                and 0 <= v <= 100.0
                and (
                    not r["spill"]
                    or (
                        r["spill"]["offset_m"] is not None
                        and 0 <= r["spill"]["offset_m"] <= 100.0
                    )
                )
            )

        group["near"] = summarize([r for r in selected if local(r)])
        result["analysis"][name] = dict(
            total=sum(selector(t) for t in data),
            positive=len(selected),
            all_supported=all(r.get("meets", False) for r in group.values()),
        )
    return result


if __name__ == "__main__":
    r = run()
    print(r["analysis"])
    for period, b in r["groups"].items():
        for key, c in b.items():
            print(
                period,
                key,
                c["singles"],
                c["parallel"],
                c.get("stage"),
                c.get("discharge"),
                c.get("energy"),
            )
        print(b["all"].get("ordinary", {}).get("froude"))
    emit(r, "capacity")
