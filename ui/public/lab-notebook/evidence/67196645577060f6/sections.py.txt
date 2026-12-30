"""Direct survey matching. No optical labels enter site or time selection."""

from datetime import datetime
import numpy as np
import shapely
from shapely.geometry import LineString
from inputs import HERE, OLD, digest, read, emit
from capacity import components
from wiring import context
from channel_grid import make
from pixels import cases, POSE
from support import group


def select():
    all0 = read(HERE / "dates.json")
    candidates = components()[0]
    station = context()
    line = shapely.line_merge(station["reach"])
    assert line.geom_type == "LineString" and line.coords[0][1] > line.coords[-1][1]
    origin = line.project(station["stations"]["federal"])
    records = {}
    chosen = {}
    for d in all0["selected"]:
        offer = all0["observations"][d]
        at = datetime.fromisoformat(offer["time"])
        picks = {}
        for t, v in candidates.items():
            if t[:4] < "2017":
                continue
            dt = (datetime.fromisoformat(t) - at).total_seconds() / 3600.0
            if abs(dt) > 72.0:
                continue
            dh = v["stage"] - offer["standard"]["stage"]
            offset = v["main"]["offset_m"]
            good = (
                v["positive"]
                and v["spill"] is None
                and offset is not None
                and abs(offset) <= 100.0
                and abs(dh) <= 0.1
            )
            entry = dict(
                dt=dt,
                dh=dh,
                offset=offset,
                positive=v["positive"],
                parallel=v["spill"] is not None,
                good=good,
                visit=v["visit"],
                quality=v["quality"],
                width=v["main"]["width"],
            )
            picks[t] = entry
        records[d] = picks
        supported = [t for t, v in picks.items() if v["good"]]
        if supported:
            best = min(
                supported, key=lambda t: (abs(picks[t]["dt"]), abs(picks[t]["dh"]), t)
            )
            chosen[d] = best
    retained = {}
    assigned = set()
    for d, t in sorted(chosen.items(), key=lambda v: abs(records[v[0]][v[1]]["dt"])):
        if records[d][t]["visit"] not in assigned:
            retained[d] = t
            assigned.add(records[d][t]["visit"])
    return dict(
        origin=origin,
        all=records,
        pairs=retained,
        control=digest(OLD / "capacity.json"),
        input=digest(HERE / "dates.json"),
    ), line


def transect(line, at, width, bank, photos):
    assert 25.0 < at < line.length - 25.0
    x, y = line.interpolate(at).coords[0]
    vector = np.diff(
        np.array([line.interpolate(at + j).coords[0] for j in (-20.0, 20.0)]), axis=0
    )[0]
    normal = np.array([-vector[1], vector[0]]) / np.linalg.norm(vector)

    def coord(t):
        return np.array([x, y]) + normal * t

    strip = LineString([coord(-120.0), coord(120.0)]).intersection(bank)
    nominal = LineString([coord(-width * 0.5), coord(width * 0.5)])
    n = int(np.ceil(width))
    centres = (np.arange(n) + 0.5) * width / n - 0.5 * width
    positions = np.array([(~POSE) * tuple(coord(t)) for t in centres])
    ix = np.floor(positions).astype(int)
    cols, rows = ix.T
    report = dict(
        mapped=strip.length,
        overlap=nominal.intersection(bank).length,
        n=n,
        cells=len(np.unique(ix, axis=0)),
    )
    if photos:
        valid = photos["labels"]["green_nir"][0]
        points = valid[rows, cols]
        report.update(
            clear_m=float(points.mean() * width),
            accepted=bool(points.mean() >= 0.8),
            wet_m={
                k: float((points & v[1][rows, cols]).mean() * width)
                for k, v in photos["labels"].items()
            },
        )
    return report


def run():
    report, line = select()
    records = {**cases("first"), **cases("later")}
    bank = make().bank
    rows = report["tests"] = {}
    for d, t in report["pairs"].items():
        v = report["all"][d][t]
        checks = {
            str(k): transect(
                line,
                report["origin"] + v["offset"] + k,
                v["width"],
                bank,
                records.get(d),
            )
            for k in (-10, 0, 10)
        }
        rows[d] = dict(
            time=t,
            primary=abs(v["dt"]) <= 24.0,
            fair=v["quality"] in ("Fair", "Good", "Excellent"),
            supported=all(z.get("accepted", False) for z in checks.values()),
            transects=checks,
            flow_class=group(records[d]["discharge"]) if d in records else None,
        )
    report["counts"] = {
        k: sum(r["supported"] and (r["primary"] or k == "wider") for r in rows.values())
        for k in ("primary", "wider")
    }
    return report


if __name__ == "__main__":
    import sys

    if "preview" in sys.argv:
        z = select()[0]
        print(z["pairs"])
        for d, t in z["pairs"].items():
            print(d, z["all"][d][t])
    else:
        z = run()
        print(z["counts"])
        for d, r in z["tests"].items():
            print(d, r["supported"], r["transects"]["0"])
        emit(z, "coincidences")
