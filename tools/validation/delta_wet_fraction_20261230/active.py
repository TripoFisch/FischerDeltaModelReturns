"""Select the ground subset before aggregation. Never update the solved water inventory."""
import json
from pathlib import Path
import sys
import numpy as np
import rasterio
from scipy.ndimage import label
from evaluate import BLOCK, MEAN, IDS, SCALE, AREA, KY, START, END
from evaluate import ground, imagery, observations, evaluate, slices, heights


def selected(path):
    spec = next(b for b in ground.config(imagery.REGION)['area'] if b['name'] == 'new_hope')
    with rasterio.open(path) as src:
        z = src.read(1).astype(float)
        row, col = np.indices(z.shape)
        x, y = src.transform * (col + .5, row + .5)
        seed = src.index(*spec['seed'])
    ix = np.floor((x - BLOCK.lon0) * SCALE / BLOCK.dx).astype(int)
    iy = np.floor((y - BLOCK.lat0) * KY / BLOCK.dx).astype(int)
    index = ix + iy * BLOCK.nx
    inside = (ix >= 0) & (ix < BLOCK.nx) & (iy >= 0) & (iy < BLOCK.ny)
    low = inside & np.isin(index, IDS) & (z < spec['top'])
    basin, _ = label(low)
    assert basin[seed] > 0
    for name, mask in [('local', low), ('connected', basin == basin[seed])]:
        c = index[mask]
        p = np.argsort(c)
        elev = z[mask][p]
        left, right = [np.searchsorted(c[p], IDS, side=side) for side in ('left', 'right')]
        yield name, [elev[i:j] for i, j in zip(left, right, strict=True)]


def study(root):
    archive = json.loads((Path(__file__).parent/'scores.json').read_bytes())
    path = root / 'terrain.tif'
    full = heights(path)
    labels, alpha = observations(root)
    report = {}
    for name, cells in [*selected(path), ('survey', full)]:
        entry = report[name] = {'empty': sum(len(z)==0 for z in cells),
                                'terrain_samples':sum(map(len, cells))}
        levels = []
        for z, h in zip(cells, MEAN, strict=True):
            if not len(z):
                levels.append(np.full(8, h))
                continue
            sl = slices(z, np.ones(len(z)), 8)
            levels.append(sl if name == 'survey' else sl + h - sl.mean())
        # At a level above both beds the only difference is the mean elevation.
        diff = (MEAN - np.asarray(levels).mean(axis=1)) * AREA
        entry['deep_net_m3'] = float(diff.sum())
        entry['deep_absolute_m3'] = float(abs(diff).sum())
        if name != 'survey':
            assert abs(diff).max() < 1.e-7
        for part, key in enumerate(('majority','core')):
            b = archive[key]['flat']
            r = entry[key] = evaluate(levels, labels, part, alpha)
            r['passes'] = bool(r['midpoint']['errors'] < b['midpoint']['errors']
                               and r['total'] <= b['total']
                               and all(r['spatial'][k]['iou'] >= b['spatial'][k]['iou'] for k in (START, END)))
    return report


if __name__ == '__main__':
    print(json.dumps(study(Path(sys.argv[1])), indent=2, allow_nan=False))
