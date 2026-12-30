"""Map a measured channel onto ten-metre pixels with an explicit half-cell phase."""

from functools import lru_cache
from dataclasses import dataclass

import numpy as np
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from rasterio.transform import Affine
import shapely
from shapely.geometry import LineString, shape
from shapely.affinity import translate
from inputs import HERE, emit, digest
from pixels import POSE, SHAPE
from geometry216 import features
from reach import mask as confirmed
from activation216 import upscale
from wiring import context
from spatial import survey
from shapes import fit_cut
from series import training
from fringe_core import reach
from hydraulic import field
from joins import learn
from strips import Section


def phase(v):
    # New cells are half a sample east and north of the old lattice.
    if v.ndim != 2 or v.dtype != bool:
        raise ValueError("Expected a two-dimensional mask")
    valid = np.zeros(v.shape, np.uint8)
    valid[1:, :-1] = v[:-1, :-1].astype(np.uint8) + v[1:, :-1] + v[:-1, 1:] + v[1:, 1:]
    return valid


def fraction(geom, origin=POSE, shape0=SHAPE, w=5):
    if w < 1 or w % 2 == 0 or geom.is_empty:
        raise ValueError("Nonempty geometry and odd grid required")
    shape1 = tuple(n * w for n in shape0)
    fine = rasterize(
        [(geom, 1)],
        out_shape=shape1,
        transform=origin * Affine.scale(1.0 / w),
        all_touched=False,
        dtype="uint8",
    )
    return fine.reshape(shape0[0], w, shape0[1], w).mean(axis=(1, 3))


@dataclass(frozen=True)
class Scene:
    frame: np.ndarray
    channel: object
    bank: object
    model: object
    masks: dict
    data: dict


def make():
    info = context()
    channel = info["reach"]
    model = info["model"].intersection(info["bounds"])
    _, maps = features()
    (area,) = [
        shape(transform_geom(4326, 32610, e["geometry"]))
        for e in maps["area"]
        if {k.lower(): v for k, v in e["properties"].items()}["permanent_identifier"]
        == info["report"]["polygon"]
    ]
    assert area.is_valid
    barrier, variants = confirmed()
    assert barrier is not None and all(row["supported"] for row in variants)
    active = phase(upscale(barrier)) == 4
    frame = phase(np.ones_like(active)) == 4
    assert not np.any(active & ~frame)
    rows, cols = np.indices(SHAPE)
    p = shapely.points(*POSE * (cols + 0.5, rows + 0.5))
    dist = shapely.distance(channel, p)
    position = shapely.line_locate_point(model, p)
    corridor = active & (dist <= 100.0)
    downstream = corridor & (position > 0.0)
    section = downstream & (position <= 100.0)
    domains = dict(
        grid=frame, reach=active, corridor=corridor, lower=downstream, section=section
    )
    assert all(k.any() for k in domains.values())
    j, i = (~POSE) * info["stations"]["federal"].coords[0]
    assert 0 < i < SHAPE[0] and 0 < j < SHAPE[1]
    (other,) = [
        shape(transform_geom(4326, 32610, e["geometry"]))
        for e in maps["area"]
        if {k.lower(): v for k, v in e["properties"].items()}["ftype"] == 460
    ]
    rejected = rasterize(
        [(other, 1)], out_shape=SHAPE, transform=POSE, all_touched=True, dtype="uint8"
    )
    assert not np.any(active & rejected)
    summary = dict(
        samples={k: int(v.sum()) for k, v in domains.items()},
        channel_length_m=channel.length,
        modeled_length_m=model.length,
        hydro_area_m2=area.intersection(info["bounds"]).area,
        nominal_polygon_m2=float(fraction(area).sum() * 100),
        other_intersection=0,
        conversion=list(POSE),
        variants=variants,
    )
    return Scene(frame, channel, area, model, domains, summary)


def tests():
    pose = Affine(10.0, 0.0, 0.0, 0.0, -10.0, 50.0)
    grid = (5, 5)
    channel = LineString([(24.0, 50.0), (24.0, 0.0)])
    solid = fraction(channel.buffer(5.0, cap_style=2), pose, grid)
    assert np.isclose(solid.sum() * 100.0, 500.0) and np.all(solid[:, 2] > 0.5)
    bend = LineString([(20.0, 50.0), (20.0, 20.0), (50.0, 20.0)])
    start = fraction(bend.buffer(4.0), pose, grid)
    moved = fraction(
        translate(bend.buffer(4.0), 100.0, -100.0),
        Affine.translation(100.0, -100.0) * pose,
        grid,
    )
    assert np.array_equal(start, moved)
    box = np.zeros((3, 3), bool)
    box[1:, 1:] = True
    vote = phase(box)
    assert vote[1, 1] == 2 and vote[2, 1] == 4 and vote[1, 0] == 1
    return dict(phase=vote.tolist(), translated=True, turn=True, straight=True)


@lru_cache(maxsize=5)
def earlier(year):
    archive = {d: v for d, v in training().items() if d[:4] != year}
    return fit_cut(archive, year)


def visible(stage, date):
    site = survey()
    original = site["z"] < stage
    excluded = date[:4] if date[:4] < "2020" else "none"
    cfg = earlier(excluded)
    raw = cfg["network"]["shelf"].solve(*cfg["surface"].costs(stage), 0.5)
    proposed = np.where(upscale(site["core"]), upscale(raw), original)
    local = reach(proposed, site["channel"], site["barrier"])
    candidate = np.where(upscale(site["core"]), local, original)
    return phase(original) > 2, phase(candidate) > 2


def dimensions():
    data = {d: r for d, r in field("near", False).items() if d[:4] < "2020"}
    values = np.array(
        [[r[k] for k in ("stage", "width", "area")] for r in data.values()]
    )
    h, b, a = values.T
    section = Section.fit(h, b, a)
    rating = learn(data)

    def predict(level, flow):
        shapes, outside = rating.estimate(flow)
        eval_width = section.predict(level)[0]
        beyond = not min(h) <= level <= max(h)
        return dict(
            reference=float(shapes["reference"][0]),
            joined=float(shapes["joined"][0]),
            stage=eval_width if not beyond else float(shapes["reference"][0]),
            rectangle=float(np.median(b)),
        ), dict(flow=outside, stage=beyond)

    return predict


class Placement:
    def __init__(self):
        self.scene = make()
        self.hydro = fraction(self.scene.bank)
        self.width = dimensions()
        self.limit = phase(survey()["barrier"]) == 0

    def ribbon(self, b, dx=0.0, dy=0.0, clip=False, phase_shift=0.0):
        if b <= 0:
            return np.zeros(SHAPE)
        geom = self.scene.channel.buffer(b * 0.5)
        if dx or dy:
            geom = translate(geom, dx, dy)
        if clip:
            geom = geom.intersection(self.scene.bank)
        return (
            fraction(geom, Affine.translation(phase_shift, phase_shift) * POSE)
            * self.limit
        )

    def models(self, d, r):
        h, q = r["stage"], r["discharge"]
        base, contact = visible(h, d)
        physical, flags = self.width(h, q)
        choices = {k: self.ribbon(w) > 0.5 for k, w in physical.items()}
        clipped = self.ribbon(physical["stage"], clip=True) > 0.5
        guesses = dict(
            static=(self.hydro > 0.5) & self.limit,
            terrain=base,
            contact=contact,
            clipped=clipped,
            combined=contact | clipped,
            **choices,
        )
        for key, dx, dy, sub in [
            ("east", 10.0, 0.0, 0.0),
            ("west", -10.0, 0.0, 0.0),
            ("north", 0.0, 10.0, 0.0),
            ("south", 0.0, -10.0, 0.0),
            ("phase", 0.0, 0.0, 0.9),
        ]:
            guesses[key] = self.ribbon(physical["stage"], dx, dy, phase_shift=sub) > 0.5
        return guesses, physical, flags


if __name__ == "__main__":
    a = make()
    result = dict(source=digest(HERE / "wiring.json"), checks=tests(), data=a.data)
    print(a.data["samples"], a.data["hydro_area_m2"], a.data["nominal_polygon_m2"])
    emit(result, "geometry")
