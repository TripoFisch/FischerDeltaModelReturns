"""Field boundaries, excluded regions, paired counts and translated line tests."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import numpy as np
import shapely
from shapely.geometry import shape
from rasterio.warp import transform_geom
from field_sources import CACHE, read, sha, emit, HERE
from landrecords import source
from layers import available
from fixedline import line
from pixels import POSE


@dataclass
class Land:
    geometries: list
    classes: list
    tree: object
    boundary: object

    @classmethod
    def build(cls, geometries, codes):
        if len(geometries) == 0 or len(geometries) != len(codes):
            raise ValueError("Need identified fields")
        lines = [p.boundary for p in geometries]
        return cls(
            geometries, codes, shapely.STRtree(geometries), shapely.union_all(lines)
        )

    def locate(self, x, y):
        x, y = np.broadcast_arrays(x, y)
        a, b = self.tree.query(shapely.points(x.ravel(), y.ravel()), predicate="within")
        seen = np.bincount(a, minlength=x.size)
        out = np.full(x.size, -1, dtype=int)
        out[a] = b
        out[seen > 1] = -2
        return out.reshape(x.shape)


def read_fields(year, path):
    rows, receipt = source(year, path)
    meta = read(CACHE / f"paddock-{year}-0.json")
    legend = {
        v["value"]: v["label"]
        for v in meta["drawingInfo"]["renderer"]["uniqueValueInfos"]
    }
    shapes = []
    codes = []
    invalid = 0
    for obj in rows:
        if not obj.get("geometry"):
            invalid += 1
            continue
        polygon = shape(transform_geom(4326, 32610, obj["geometry"]))
        if (
            not polygon.is_valid
            or polygon.is_empty
            or polygon.geom_type not in ("Polygon", "MultiPolygon")
        ):
            invalid += 1
            continue
        code = obj["properties"]["SYMB_CLASS"].strip()
        assert code in legend
        shapes.append(polygon)
        codes.append(code)
    item = read(CACHE / f"map-{year}.json")
    return Land.build(shapes, codes), dict(
        receipt,
        returned=len(rows),
        included=len(shapes),
        invalid=invalid,
        classes=dict(Counter(codes)),
        service_created=datetime.fromtimestamp(
            item["created"] / 1.0e3, timezone.utc
        ).isoformat(),
        legend={k: legend[k] for k in sorted(set(codes))},
    )


def segment(edge, offset=0.0):
    return POSE * edge.points(offset / 10.0, 0.5, edge.length)


def score_line(edge, boundary, displacement=0.0):
    x, y = segment(edge, displacement)
    r = shapely.distance(shapely.points(x, y), boundary)
    if r.shape != (edge.length,) or not np.isfinite(r).all():
        raise ValueError("Missing boundary")
    return dict(
        n=len(r),
        mean=float(r.mean()),
        p10_50_90=np.percentile(r, [10, 50, 90]).tolist(),
        within10=int((r <= 10.0).sum()),
        within20=int((r <= 20.0).sum()),
    )


def offsets(edge, boundary):
    measured = score_line(edge, boundary)
    data = {str(v): score_line(edge, boundary, v)["mean"] for v in range(-500, 501, 10)}
    controls = np.array([score for k, score in data.items() if abs(int(k)) >= 40])
    fraction = float(np.mean(controls > measured["mean"]))
    return dict(
        measured=measured,
        shift_m=data,
        n=len(controls),
        worse=fraction,
        qualifies=bool(
            fraction >= 0.90 and measured["within20"] >= 0.80 * measured["n"]
        ),
    )


def pairing(edge, fields):
    def codes(idx):
        return dict(Counter(fields.classes[k] if k >= 0 else "unknown" for k in idx))

    result = {}
    for width in (1, 3, 10):
        sides = []
        for sign in (1, -1):
            ids = np.concatenate(
                [
                    fields.locate(*segment(edge, sign * (i * 10.0 + 5.0)))
                    for i in range(width)
                ]
            )
            sides.append(ids)
        a, b = sides
        ok = (a >= 0) & (b >= 0)
        result[str(10 * width)] = dict(
            n=a.size if type(a.size) == int else int(a.size),
            paired=int(ok.sum()),
            different=int((ok & (a != b)).sum()),
            first=codes(a),
            second=codes(b),
            ambiguous=int(((a == -2) | (b == -2)).sum()),
        )
    return result


def check():
    p = shapely.box(0, 0, 10, 10)
    q = shapely.box(5, 0, 15, 10)
    test = Land.build([p, q], ["A", "B"])
    values = test.locate([-1, 1, 7, 12, 15], 5)
    assert values.tolist() == [-1, 0, -2, 1, -1]
    return dict(shared_edge_unknown=True, overlap_excluded=True)


def run():
    tests = check()
    edge = line()
    report = {}
    qualified = []
    for year, path in available():
        land, receipt = read_fields(year, path)
        test = offsets(edge, land.boundary)
        if test["qualifies"] and year < 2023:
            qualified.append(year)
        report[str(year)] = dict(source=receipt, paired=pairing(edge, land), line=test)
    return dict(
        reference=sha(HERE / "frame.json"),
        earlier=qualified,
        strong=len(qualified) >= 2,
        checks=tests,
        years=report,
    )


if __name__ == "__main__":
    evidence = run()
    for y, r in evidence["years"].items():
        print(
            y,
            r["source"]["classes"],
            r["source"]["invalid"],
            r["line"]["measured"],
            r["line"]["worse"],
            r["paired"],
        )
    emit(evidence, "land")
