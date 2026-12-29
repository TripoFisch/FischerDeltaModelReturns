"""Unadjusted grid endpoints are important here. Replicate the operator in NAD83 10N."""

from axis_profile import shapes, PROJ
from sherman import SCR, HERE, save
from shapely.geometry import Point, LineString
import numpy as np, pandas as pd, hashlib, json


def angle(a, b):
    return np.degrees(np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b))


def survey():
    photo = json.loads((HERE / "hunter-sources.json").read_bytes())
    for source in ("hun.html", "hunter.jpg"):
        x = (SCR / source).read_bytes()
        assert hashlib.sha256(x).hexdigest() == photo[source]["sha256"]
    x = (SCR / "hun.html").read_text()
    assert "38.156000" in x and "-122.052700" in x and "ELECTRICAL" in x
    point = Point(PROJ.transform(-122.0527, 38.156))
    shapes0, nodes = shapes()
    data = []
    lines = {}
    for k, shape in shapes0.items():
        line = LineString(shape.points)
        if line.distance(point) > 600:
            continue
        assert len(shape.parts) == 1
        dist = line.project(point)
        lines[k] = line
        data.append(
            dict(
                id=k,
                length=line.length,
                to_line=line.distance(point),
                along=dist,
                fraction=dist / line.length,
                to_first=point.distance(Point(line.coords[0])),
                to_last=point.distance(Point(line.coords[-1])),
            )
        )
    table = pd.DataFrame(data).sort_values("to_line")
    table.to_csv(HERE / "hunter-survey.csv", index=False)
    print(table.round(1).to_string(index=False))
    ratios = []
    for j, s in [(376, [463, 543, 528]), (428, [522, 523, 528])]:
        node = Point(nodes[j].points[0])
        for d in [40.0, 100.0, 200.0]:
            outward = []
            for k in s:
                line = lines[k]
                if Point(line.coords[0]).distance(node) > Point(
                    line.coords[-1]
                ).distance(node):
                    line = LineString(list(line.coords)[::-1])
                v = np.array(line.interpolate(d).coords[0]) - np.array(line.coords[0])
                outward.append(v)
            for k, v in zip(s[:2], outward[:2]):
                ratios.append(
                    dict(
                        node=j,
                        branch=k,
                        scale=d,
                        turn=angle(-v, outward[2]),
                        side=angle(outward[2], v),
                        gap=lines[k].distance(node),
                        axialgap=lines[528].distance(node),
                        instrument=node.distance(point),
                        offset=angle(
                            outward[2],
                            np.array(point.coords[0]) - np.array(node.coords[0]),
                        ),
                    )
                )
    pd.DataFrame(ratios).to_csv(HERE / "hunter-turns.csv", index=False)
    print(pd.DataFrame(ratios).query("scale==100").round(1).to_string(index=False))


if __name__ == "__main__":
    survey()
