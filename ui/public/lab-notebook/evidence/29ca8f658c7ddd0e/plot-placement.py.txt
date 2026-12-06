"""Static map-coordinate comparison from real geometry, not a browser screenshot.
python plot-placement.py REPO CAPTURE/ui-verification
"""
import hashlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from shapely.geometry import shape, box
from shapely.strtree import STRtree

repo, out = map(Path, sys.argv[1:])
receipt = {}
for region in ('rhine-meuse', 'columbia'):
    data = json.loads((out / f'{region}-placement.json').read_text())
    mask_path = repo / 'regions' / region / 'display_water.json'
    asset = json.loads(mask_path.read_text(encoding='utf-8'))
    geoms = [shape(f['geometry']) for f in asset['geojson']['features']]
    tree = STRtree(geoms)
    # Independent GEOS point classification of every retained UI probe.
    checked = 0
    for q in data['network'] + data['mesh']:
        if q['after'] is None:
            continue
        from shapely.geometry import Point
        p = Point(q['after'])
        assert any(geoms[int(i)].covers(p) for i in tree.query(p)), q
        checked += 1
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    for row, panel in enumerate(data['panels']):
        w, s, e, n = panel['box']
        view = box(w, s, e, n)
        clipped = []
        for idx in tree.query(view):
            g = geoms[int(idx)].intersection(view)
            if not g.is_empty:
                clipped.extend([g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon'])
        for column, phase in enumerate(('before', 'after')):
            ax = axes[row, column]
            ax.set_facecolor('#e5e2d9')
            for g in clipped:
                ax.add_patch(Polygon(g.exterior.coords, facecolor='#d6eaf5', edgecolor='#91afbf', linewidth=0.3))
                for ring in g.interiors:
                    ax.add_patch(Polygon(ring.coords, facecolor='#e5e2d9', edgecolor='#91afbf', linewidth=0.3))
            points = [q[phase] for q in data['network'] + data['mesh'] if q[phase] is not None and w <= q[phase][0] <= e and s <= q[phase][1] <= n]
            if points:
                ax.scatter(*zip(*points), s=2.2, c='#1f5f99', alpha=.75, linewidths=0)
            for c in data['connections']:
                if w <= c['lon'] <= e and s <= c['lat'] <= n:
                    ax.scatter([c['lon']], [c['lat']], s=24, marker='s', facecolors='none', edgecolors='#555')
                    ax.annotate(c['name']+' inflow\nupstream channel not modelled', (c['lon'], c['lat']), xytext=(-120, 35), textcoords='offset points', fontsize=8, arrowprops={'arrowstyle':'-', 'color':'#555'})
            ax.set_xlim(w, e); ax.set_ylim(s, n)
            import math
            ax.set_aspect(1 / math.cos(math.radians((s+n)/2)))
            after_label = 'Unsupported ambient positions omitted' if region == 'rhine-meuse' else 'Bank-constrained display placement'
            ax.set_title(panel['name']+'\n'+('Original display placement' if phase == 'before' else after_label), fontsize=10)
            ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude')
            ax.grid(alpha=.15)
    if region == 'rhine-meuse':
        fig.suptitle('Rhine — display-only test on the original, incorrect mesh\n'
                     'Deterministic geometry probes; this figure does not show the hydraulic domain repair.\n'
                     'Actual modelled tracer positions and mass are unchanged.', fontsize=10)
    else:
        fig.suptitle(region+' — deterministic geometry probes, unchanged model state\nAmbient display only; actual modelled tracer positions and mass are unchanged', fontsize=12)
    file = out / f'{region}-placement-comparison.png'
    fig.savefig(file, dpi=150)
    plt.close(fig)
    receipt[region] = {'retained_points_independently_checked_with_GEOS': checked, 'mask_sha256': hashlib.sha256(mask_path.read_bytes()).hexdigest(), 'plot_sha256': hashlib.sha256(file.read_bytes()).hexdigest()}
receipt['scope'] = 'Source-coordinate diagnostic plots, not screenshots. Water polygons are the same captured basemap source, clipped to display support. Probe locations are deterministic geometry samples, not live particle states. Independent GEOS check confirms retained positions only; no hydraulic validity or skill claim.'
(out/'plot-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))
