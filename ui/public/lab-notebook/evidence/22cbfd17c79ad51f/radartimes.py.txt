"""Independent local radar and clean-height match inventory."""

from datetime import datetime
from field_sources import PREVIOUS, HERE, read, sha, emit
from fixedline import TARGET
from history import collect
from radar216 import source
from inputs import MARGIN


def height(t, levels):
    nearby = sorted(k for k in levels if abs((k - t).total_seconds()) <= 1800)
    earlier = [k for k in nearby if k <= t]
    later = [k for k in nearby if k >= t]
    if not earlier or not later:
        return None
    a, b = earlier[-1], later[0]
    if a == b:
        return levels[a]
    v = levels[a] + (levels[b] - levels[a]) * (t - a) / (b - a)
    assert min(levels[a], levels[b]) - 1.0e-9 <= v <= max(levels[a], levels[b]) + 1.0e-9
    return v


def eligible():
    frames, origin = source(2023)
    assert read(MARGIN / "pairs.json")["catalog"]["2023"] == origin
    frozen = read(PREVIOUS / "duration.json")
    values, proof = collect()
    assert proof == frozen["sources"]
    levels = {k: v for k, v in values.items() if k.year == 2023}
    target = frozen["dates"][TARGET]
    at = datetime.fromisoformat(target["time"])
    stage = target["stage"]
    assert abs(height(at, levels) - stage) < 1.0e-6
    opportunities = {}
    links = {}
    for cell in frames:
        p = cell["properties"]
        t = datetime.fromisoformat(p["datetime"])
        track = str(p["sat:relative_orbit"])
        dt = (t - at).total_seconds() / 3600.0
        z = height(t, levels)
        proj = p["proj:transform"]
        compatible = (
            p["proj:epsg"] == 32610
            and proj[0] == 10.0
            and proj[4] == -10.0
            and proj[1] == proj[3] == 0.0
        )
        meta = dict(
            id=cell["id"], time=t.isoformat(), hours=dt, stage=z, compatible=compatible
        )
        opportunities.setdefault(track, []).append(meta)
        links[cell["id"]] = cell
    chosen = {}
    for track, rows in opportunities.items():
        usable = [r for r in rows if r["compatible"] and r["stage"] is not None]
        near = [
            r
            for r in usable
            if abs(r["hours"]) <= 168 and abs(r["stage"] - stage) <= 0.12
        ]

        def best(records):
            if not records:
                return None
            return min(records, key=lambda r: (abs(r["hours"]), r["id"]))

        a = best([r for r in near if r["hours"] < 0])
        b = best([r for r in near if r["hours"] >= 0])
        if a or b:
            chosen[track] = dict(
                before=a,
                after=b,
                high=best([r for r in usable if r["stage"] > 5.5 and r not in near]),
                low=best([r for r in usable if r["stage"] < 3.0 and r not in near]),
            )
    return dict(
        inventory=origin,
        observations=sha(PREVIOUS / "duration.json"),
        anchor=sha(HERE / "frame.json"),
        tracks=opportunities,
        selected=chosen,
    ), links


if __name__ == "__main__":
    evidence, _ = eligible()
    for k, v in evidence["selected"].items():
        print(
            k,
            {
                a: None
                if r is None
                else (r["time"][:10], round(r["hours"], 2), round(r["stage"], 3))
                for a, r in v.items()
            },
        )
    emit(evidence, "radar-days")
