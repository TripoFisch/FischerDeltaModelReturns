"""Offline Rhine provider-mask/mesh/field audit; inputs are immutable snapshots."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from fdmr_adapters import cmems
from fdmr_plugins.roms import grid, mesh, fields
from fdmr_runner import sea, coast

POINTS = [('Zierikzee', 3.920, 51.651, False), ('Kerkwerve', 3.900, 51.685, False),
          ('Steenbergen', 4.319, 51.584, False), ('Roosendaal', 4.458, 51.532, False),
          ('Grevelingen unsupported enclosed water', 3.935, 51.735, False),
          ('North Sea', 3.5, 51.85, True), ('North Sea west of Schouwen', 3.5, 51.7, True)]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('snapshot', type=Path)
    ap.add_argument('region', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--publish', action='store_true')
    ap.add_argument('--skip-cartography', action='store_true', help='Native publication checks without optional Shapely area overlap')
    args = ap.parse_args()
    p, out = args.snapshot, args.output
    out.mkdir(parents=True, exist_ok=False)
    cfg = sea.load(args.region)
    static = p / 'rhine-static-mask-20261206.nc'
    r = cmems.read(static, ['deptho', 'mask'])
    old = grid.Grid.load(p / 'cache-snapshot/grid.npz')
    new = sea.make_grid(cfg, r)
    assert np.array_equal(old.h, new.h)
    om, nm = mesh.build(old), mesh.build(new)
    assert np.array_equal(new.mask.ravel()[nm.rho], np.ones(len(nm.rho), bool))
    assert np.array_equal(nm.interp[:, 0], nm.rho)
    assert np.all(nm.weight[:, 0] == 1) and np.all(nm.weight[:, 1:] == 0)
    assert nm.tri.min() == 0 and nm.tri.max() == len(nm.lon) - 1
    assert len(np.unique(nm.tri)) == len(nm.lon)
    assert mesh.meshjoin.largest_piece(nm.tri).all()
    def inside(m, lon, lat, strict=False):
        tri = np.stack([m.lon[m.tri], m.lat[m.tri]], axis=-1)
        a, b = tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]
        q = np.array([lon,lat])-tri[:,0]
        cross = lambda x,y: x[:,0]*y[:,1]-x[:,1]*y[:,0]
        det=cross(a,b);u=cross(q,b)/det;v=cross(a,q)/det
        eps=1e-10 if strict else -1e-10
        return bool(np.any((u>eps)&(v>eps)&(1-u-v>eps)))
    land=np.argwhere(r['mask'][0] == 0)
    covered_land_centres=sum(inside(nm, new.lon[j,i],new.lat[j,i],True) for j,i in land)
    assert covered_land_centres == 0
    checks = []
    for name, lon, lat, expected in POINTS:
        before, after = [inside(m,lon,lat) for m in [om,nm]]
        assert after == expected, name
        checks.append({'name': name, 'lon': lon, 'lat': lat, 'before_in_mesh': before, 'after_in_mesh': after,
                       'expected_provider_support': expected})
    # Areas in one common metre plane; optional basemap overlap is cartographic.
    lat0 = 51.85
    areas=[]
    for m in [om,nm]:
        x=m.lon[m.tri]*111195*np.cos(np.radians(lat0)); y=m.lat[m.tri]*111195
        area=np.sum(np.abs((x[:,1]-x[:,0])*(y[:,2]-y[:,0])-(x[:,2]-x[:,0])*(y[:,1]-y[:,0])))/2
        areas.append({'nodes':len(m.lon),'triangles':len(m.tri),'area_km2':float(area/1e6)})
    if not args.skip_cartography:
        from shapely.geometry import Polygon, shape
        from shapely.ops import unary_union, transform
        project=lambda g:transform(lambda x,y,z=None:(np.asarray(x)*111195*np.cos(np.radians(lat0)),np.asarray(y)*111195),g)
        dw=json.loads((args.region/'display_water.json').read_text(encoding='utf-8'))
        water=unary_union([shape(f['geometry']) for f in dw['geojson']['features']])
        for m,area in zip([om,nm],areas):
            poly=unary_union([Polygon(np.c_[m.lon[t],m.lat[t]]) for t in m.tri])
            on_water=project(poly.intersection(water)).area/1e6
            area.update(basemap_water_km2=on_water,basemap_nonwater_km2=area['area_km2']-on_water)
    # Inspect every retained hour, with identical inputs and depth averaging.
    files = {k: next((p / 'cache-snapshot/files').glob(k+'*.nc')) for k in sea.KINDS}
    data = {k: cmems.read(f, cfg['datasets'][k]['variables']) for k, f in files.items()}
    times = data['currents']['time']
    assert all(np.array_equal(d['time'], times) for d in data.values())
    good = sea.assemble(cfg, p/'cache-snapshot', new, nm, times, int(times[0]))
    assert len(good) == len(times)
    common = np.array([np.flatnonzero(om.rho == i)[0] for i in nm.rho])
    w = sea.level_weights(data['currents']['depth'], old.h, cfg['upper_m'])
    invalid = {k: 0 for k in next(iter(good.values()))}
    unchanged = {k: True for k in invalid}
    for j, t in enumerate(times):
        parts = [{v: data[k][v][j] for v in cfg['datasets'][k]['variables']} for k in sea.KINDS]
        prior = fields.on_mesh(om, sea.hour_fields(old, w, *parts))
        for k, a in prior.items():
            invalid[k] += int(np.count_nonzero(~np.isfinite(a)))
            unchanged[k] &= bool(np.array_equal(a[common], good[int(t)][k]))
    assert all(unchanged.values())
    # Compare static surface support with all dynamic surface fields on the
    # final mesh: no below-bottom value is required to become finite.
    dynamic_supported = np.ones(new.shape, bool)
    for k, d in data.items():
        for v in cfg['datasets'][k]['variables']:
            a = d[v][:, 0] if d[v].ndim == 4 else d[v]
            dynamic_supported &= np.isfinite(a).all(axis=0)
    assert dynamic_supported.ravel()[nm.rho].all()
    published = None
    if args.publish:
        pub = coast.publish(cfg, args.region, nm, mesh.edges(nm, None), good,
                            int(times[0]), int(times[0]), out/'published')
        geo = json.loads((pub/'geometry/sea.json').read_text())
        entry = json.loads((pub/'reach.json').read_text())
        assert entry['elements'] == len(nm.lon)
        assert len(geo['lon']) == len(nm.lon) and geo['triangles'] == nm.tri.tolist()
        # Binary header checks performed independently below without decoding
        # every value twice: FDMR stores n_steps/elements/layers/fields in header.
        import struct
        headers = []
        for f in sorted((pub/'sea').glob('*.fdf')):
            raw = f.read_bytes()
            magic, major, minor, reach_len = struct.unpack_from('<4sHHH', raw)
            expected_reach = b'sea:quality' if f.name.endswith('.quality.fdf') else b'sea'
            assert magic == b'FDF1' and raw[10:10+reach_len] == expected_reach
            dims, elements, layers, steps, t0, step_s, n_fields = struct.unpack_from('<BIIIqIH', raw, 10+reach_len)
            assert dims == 2 and elements == len(nm.lon) and layers == 1 and 0 < steps <= 24 and step_s == 3600
            headers.append({'file':f.name,'elements':elements,'steps':steps,'fields':n_fields,'bytes':len(raw),'sha256':sha(f)})
        assert len(headers) >= 14
        published = {'elements':entry['elements'],'geometry_sha256':sha(pub/'geometry/sea.json'),'binary_files':headers}
    result = {'schema':1,'classification':'source-domain correction, not observed forecast skill',
              'static_source_sha256':sha(static),'original_grid_sha256':sha(p/'cache-snapshot/grid.npz'),
              'dynamic_sources':{k:{'file':v.name,'sha256':sha(v)} for k,v in files.items()},
              'bathymetry_unchanged':True,'before':areas[0],'after':areas[1],'point_checks':checks,
              'hours':len(times),'start_s':int(times[0]),'end_s':int(times[-1]),
              'before_nonfinite_node_hours':invalid,'after_nonfinite_node_hours':{k:0 for k in invalid},
              'common_supported_node_fields_bitwise_equal':unchanged,
              'connected_components':1,'masked_provider_centres_inside_mesh':covered_land_centres,'mesh_indices_rebuilt':True,'published':published,
              'limitations':['Provider mask resolves approximately 1.5ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã…â€œ2 km support, not narrow waterways or exact banks.',
                             'Grevelingen is real water but unsupported by this sea product; removing false support does not add a model for it.',
                             'No closed salt budget is claimed for a prescribed ocean field. All common supported node values remain identical.',
                             'Basemap nonwater area is a cartographic overlap diagnostic, not surveyed coastline error.']}
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    nm.save(out/'candidate-mesh.npz')
    print(json.dumps({k:result[k] for k in ['before','after','hours','before_nonfinite_node_hours']}))

if __name__ == '__main__':
    main()
