"""Test true end connections, then noded intersections as a separate upper case."""

from itertools import product
import shapely
import numpy as np
from linepaths import checks, graph
from countylines import load
from field_sources import emit, HERE, read, sha
from edge_routes import geom, line, collect
from farmgrid import segment


def run():
    paths, labels, k, proof = load()
    base, source = collect()
    county = paths[k]
    line0 = geom(line(), 0.0)
    origin = line0.interpolate(0.5, normalized=True)
    x, y = segment(line())
    points = shapely.points(x, y)
    dist = shapely.distance(county, points)
    ref = read(HERE / "controls.json")
    bank = [t for key in ("levee", "embankment", "county-levee") for t in base[key]]
    works = [
        t for key in ("county-gate", "county-pump", "county-weir") for t in base[key]
    ]
    roads = [
        t
        for name, ls in base.items()
        if name.startswith("roads-") or name == "rail"
        for t in ls
    ]
    paths0 = (
        [county]
        + base["ditches"]
        + base["other-lines"]
        + base["named-drain"]
        + base["tule"]
    )
    county_end = {i for i, m in enumerate(labels) if m == "Tule Canal"}
    if not county_end:
        raise ValueError("No named county canal")
    fed_end = set(range(len(paths0) - len(base["tule"]), len(paths0)))
    full = paths + paths0[1:]
    full_end = county_end | {i + len(paths) - 1 for i in fed_end}
    assert min(fed_end) > 0 and k not in county_end
    results = {}
    for group, lines, start, sinks in [
        ("county", paths, k, county_end),
        ("federal_target_only", paths0, 0, fed_end),
        ("combined", full, k, full_end),
    ]:
        arms = results[group] = {}
        for tol, planar in product((1.0, 5.0, 10.0, 30.0), [False, True]):
            answer = graph(lines, start, origin, sinks, tol, planar)
            name = ("cross_" if planar else "ends_") + str(tol)
            arms[name] = None
            if answer:
                travel = shapely.union_all(answer.pieces)
                arms[name] = dict(
                    length_m=answer.distance,
                    maximum_gap=answer.max_gap,
                    joins=answer.joins,
                    barriers=sum(travel.intersects(p) for p in bank),
                    roads=sum(travel.intersects(p) for p in roads),
                    controls=sum(travel.distance(p) <= 10 for p in works),
                )
    a = shapely.get_point(county, 0)
    b = shapely.get_point(county, -1)

    def proximity(point):
        return dict(
            ditch=min(point.distance(v) for v in base["ditches"]),
            tule=min(point.distance(v) for v in base["tule"]),
            county=min(point.distance(v) for i, v in enumerate(paths) if i != k),
        )

    return dict(
        source=proof,
        tests=checks(),
        anchor=sha(HERE / "frame.json"),
        land=sha(HERE / "land.json"),
        coverage={str(d): int((dist <= d).sum()) for d in (5, 10, 20)},
        line_m=np.percentile(dist, [0, 50, 100]).tolist(),
        projected={
            str(v): int(
                (
                    shapely.distance(county, shapely.points(*segment(line(), v))) <= 5
                ).sum()
            )
            for v in (-30, -10, -5, 0, 5, 10, 30)
        },
        end_a=proximity(a),
        end_b=proximity(b),
        tests_other=len(ref["lines"]) - 1,
        paths=results,
        closest_ditch=min(county.distance(v) for v in base["ditches"]),
    )


if __name__ == "__main__":
    r = run()
    print(r["coverage"], r["line_m"], r["projected"])
    print(r["end_a"], r["end_b"])
    for k, v in r["paths"].items():
        print(
            k,
            {
                n: None
                if not p
                else (
                    round(p["length_m"]),
                    round(p["maximum_gap"], 2),
                    p["barriers"],
                    p["roads"],
                    p["controls"],
                )
                for n, p in v.items()
            },
        )
    emit(r, "path")
