"""Test subcell inundation against corrected Landsat footprints.

The intermediate-date reconstruction uses two measured endpoints and is
not a forecast. Each endpoint estimate uses only the other spatial half.
"""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import rasterio
from fdmr_plugins.flooded import KY, ground
from storage import Storage, slices, threshold, verify

SOURCE = Path(__file__).resolve().parents[1] / 'new_hope_events_20261230'
sys.path.insert(0, str(SOURCE))
import imagery

START, MID, END = '1986-03-21', '1986-04-06', '1986-04-22'
BLOCK, IDS = imagery.BLOCK, imagery.IDS
AREA = BLOCK.dx**2
TILES = (IDS % BLOCK.nx // 10 + IDS // BLOCK.nx // 10) % 2
MEAN = np.asarray(BLOCK.bed)[IDS]
SCALE = ground.raster_longitude_m(imagery.REGION, 'new_hope', BLOCK)


def heights(path):
    receipt = json.loads((SOURCE / 'elevation.json').read_bytes())
    assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt['sha256']
    with rasterio.open(path) as src:
        z = src.read(1, masked=True).filled(np.nan)
        assert np.isfinite(z).all() and src.crs.to_epsg() == 4326
        row, col = np.indices(z.shape)
        x, y = src.transform * (col + .5, row + .5)
    ix = np.floor((x - BLOCK.lon0) * SCALE / BLOCK.dx).astype(int)
    iy = np.floor((y - BLOCK.lat0) * KY / BLOCK.dx).astype(int)
    ok = (ix >= 0) & (ix < BLOCK.nx) & (iy >= 0) & (iy < BLOCK.ny)
    code = (iy * BLOCK.nx + ix)[ok]
    perm = np.argsort(code)
    v = z[ok][perm].astype(float)
    a = np.searchsorted(code[perm], IDS)
    b = np.searchsorted(code[perm], IDS, side='right')
    assert (b-a).min() > 0
    return [v[i:j] for i, j in zip(a, b, strict=True)]


def observations(path):
    reference = json.loads((SOURCE.parent / 'ground_projection_20261230/recheck.json').read_bytes())['scenes']
    catalog = json.loads((path / 'catalog.json').read_bytes())['features']
    corners = np.array([BLOCK.where(int(c), longitude_m=SCALE) for c in IDS])
    labels, times = {}, {}
    with patch.object(imagery, 'CORNERS', corners), patch.object(imagery, 'KX', SCALE):
        for scene in catalog:
            d = scene['properties']['datetime'][:10]
            if d not in reference:
                continue
            info, states = imagery.labels(scene)
            assert info == reference[d]['corrected']
            if info['sufficient']:
                labels[d] = states
                times[d] = datetime.fromisoformat(info['acquisition'])
    return labels, (times[MID]-times[START]) / (times[END]-times[START])


def build(fine, name):
    if name == 'flat':
        return [np.array([v]) for v in MEAN]
    if name == 'full':
        return fine
    raw = [slices(z, np.ones(len(z)), 8) for z in fine] if name == 'eight' else fine
    return [z + h - z.mean() for z, h in zip(raw, MEAN, strict=True)]


def classify(z, valid, obs):
    ranked = np.sort(z[valid])
    count = int((obs[valid] == 1).sum())
    if count == 0:
        return ranked[0]
    if count == len(ranked):
        return ranked[-1]
    return (ranked[count-1] + ranked[count]) * .5


def score(mark, truth):
    valid = truth >= 0
    wet = truth == 1
    union = int(((wet | mark) & valid).sum())
    return dict(eligible=int(valid.sum()), observed=int(wet.sum()), estimated=int((mark & valid).sum()),
                errors=int(((wet != mark) & valid).sum()),
                iou=float((wet & mark).sum()/union) if union else None)


def evaluate(geometry, labels, part, alpha):
    area = np.concatenate([np.full(len(z), AREA / len(z)) for z in geometry])
    curve = Storage(np.concatenate(geometry), area)
    assert abs(curve.a[-1] / (AREA * len(IDS)) - 1) < 1.e-7
    cut = np.array([threshold(z, .5 if part == 0 else .9) for z in geometry])
    same = {d: np.zeros(len(IDS), dtype=bool) for d in labels}
    middle = np.zeros(len(IDS), dtype=bool)
    levels = []
    for half in (0, 1):
        fit = (TILES == half)
        h = {}
        for d, marks in labels.items():
            h[d] = classify(cut, fit & (marks[part] >= 0), marks[part])
            same[d][~fit] = (cut[~fit] < h[d])
        storage = (1.-alpha) * curve.volume(h[START]) + alpha * curve.volume(h[END])
        level = curve.stage(storage)
        assert abs(curve.volume(level) - storage) < 1.e-7 * storage
        middle[~fit] = cut[~fit] < level
        levels.append(dict(train=half, start=h[START], end=h[END], intermediate=level, volume=storage))
    measured = {d: score(mark, labels[d][part]) for d, mark in sorted(same.items())}
    return dict(spatial=measured, total=sum(v['errors'] for v in measured.values()), levels=levels,
                midpoint=score(middle, labels[MID][part]),
                late=sum(v['errors'] for d, v in measured.items() if d > END))


def main(path):
    physical = verify()
    fine = heights(path/'terrain.tif')
    labels, fraction = observations(path)
    report = dict(physical=physical, min_samples=min(map(len, fine)), max_samples=max(map(len, fine)),
                  fraction=fraction, location_scale=SCALE)
    for part, key in enumerate(('majority', 'core')):
        record = report[key] = {'hold':score(labels[START][part] == 1, labels[MID][part])}
        for name in ('flat','full','preserve','eight'):
            geometry = build(fine, name)
            if name in ('preserve', 'eight'):
                assert np.max(np.abs(np.array([s.mean() for s in geometry]) - MEAN)) < 1.e-10
            record[name] = evaluate(geometry, labels, part, fraction)
        r, b = record['eight'], record['flat']
        record['passes'] = (r['midpoint']['errors'] < min(b['midpoint']['errors'], record['hold']['errors'])
                            and r['total'] < b['total']
                            and all(r['spatial'][k]['iou'] >= b['spatial'][k]['iou'] for k in (START, END)))
    return report


if __name__ == '__main__':
    print(json.dumps(main(Path(sys.argv[1])), indent=2, allow_nan=False))
