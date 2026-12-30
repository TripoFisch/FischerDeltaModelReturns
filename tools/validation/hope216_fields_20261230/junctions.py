"""Recover every actual endpoint jump on the permissive route, including skipped links."""

from dataclasses import dataclass
from itertools import product
import numpy as np
from shapely.geometry import LineString
from field_sources import HERE, read, sha, emit
from pathsupport import collect, load, geom, line, graph


@dataclass(frozen=True)
class Jump:
    source: LineString
    receiving: LineString
    a: int
    b: int

    def segment(self):
        return LineString([self.source.coords[self.a], self.receiving.coords[self.b]])

    def approach(self, entry, at):
        original = self.source if entry else self.receiving
        endpoint = self.a if entry else self.b
        if at < 0 or at > original.length:
            raise ValueError("No approach support")
        return original.interpolate(at if endpoint == 0 else original.length - at)


def locate():
    county, labels, k, proof = load()
    a = collect()[0]
    paths = county + a["ditches"] + a["other-lines"] + a["named-drain"] + a["tule"]
    sinks = {i for i, z in enumerate(labels) if z == "Tule Canal"} | set(
        range(len(paths) - len(a["tule"]), len(paths))
    )
    target = geom(line(), 0.0).interpolate(0.5, normalized=True)
    r = graph(paths, k, target, sinks, 30.0)
    control = read(HERE / "path.json")["paths"]["combined"]["ends_30.0"]
    assert np.isclose(r.distance, control["length_m"])
    choices = []
    for i, j in r.spans:
        alternatives = []
        for x, y in product([0, -1], repeat=2):
            jump = Jump(paths[i], paths[j], x, y)
            if jump.segment().length <= 30.0:
                alternatives.append(jump)
        choices.append(alternatives)
    options = []
    for route in product(*choices):
        start = paths[k].project(target)
        distance = start if route[0].a == 0 else paths[k].length - start
        for previous, current in zip(route, route[1:]):
            assert previous.receiving is current.source
            if previous.b != current.a:
                distance += current.source.length
        distance += sum(j.segment().length for j in route)
        if abs(distance - r.distance) < 1.0e-6:
            options.append(route)
    assert len(options) == 1
    return options[0], r


def describe(j):
    segment = j.segment()
    limits = [min(v.length, 30.0) for v in (j.source, j.receiving)]
    axes = []
    for forward, r in zip((True, False), limits):
        p, q = (j.approach(forward, t) for t in [0.0, r])
        axes.append(np.array([p.x - q.x, p.y - q.y]) * (1 if forward else -1))

    def heading(x, y):
        if np.linalg.norm(x) == 0 or np.linalg.norm(y) == 0:
            return None
        return float(
            np.degrees(
                np.arccos(
                    np.clip(
                        x.dot(y) / (np.linalg.norm(x) * np.linalg.norm(y)), -1.0, 1.0
                    )
                )
            )
        )

    direction = np.diff(np.array(segment.coords), axis=0)[0]
    result = dict(
        jump=segment.length,
        nearest=j.source.distance(j.receiving),
        turn=heading(*axes),
        source_to_gap=heading(axes[0], direction),
        gap_to_next=heading(direction, axes[1]),
        support_m=limits,
        within_m={str(m): bool(segment.length <= m) for m in (5, 10, 20)},
    )
    return result


def run():
    route, r = locate()
    tests = [describe(j) for j in route]
    assert abs(max(d["jump"] for d in tests) - r.max_gap) < 1.0e-7
    return dict(
        routing=sha(HERE / "path.json"),
        total=r.distance,
        connected=tests,
        nonzero=sum(d["jump"] > 1.0e-4 for d in tests),
        gap_m=sum(d["jump"] for d in tests),
    )


if __name__ == "__main__":
    r = run()
    print(r["total"], r["gap_m"])
    for v in r["connected"]:
        print(
            {
                k: round(x, 2) if isinstance(x, float) else x
                for k, x in v.items()
                if k != "within_m"
            }
        )
    emit(r, "jumps")
