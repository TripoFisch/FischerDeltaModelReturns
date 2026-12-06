"""Frozen spatial/physical-depth and production-view kernel operators."""
import hashlib
import json
import math
import sys
from collections import OrderedDict, defaultdict
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.io import netcdf_file

HERE = Path(__file__).resolve().parent
PRODUCTION = HERE / 'production' / 'python'
if not PRODUCTION.exists():
    PRODUCTION = HERE.parents[2] / 'python'
sys.path.insert(0, str(PRODUCTION))
from fdmr_plugins.fvcom import fields, mesh

PRIOR = Path('/srv/fdmr-compute/research/gate-current-followup-20261206x')
VIEWS = ('mean', 'surface', 'bed')


def barycentric(point, triangle):
    a, b, c = np.asarray(triangle, float)
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if not np.isfinite(den) or den == 0 or not np.all(np.isfinite(point)):
        return None
    x, y = point
    wa = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
    wb = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
    w = np.array([wa, wb, 1 - wa - wb])
    if np.min(w) < -1e-10 or np.max(w) > 1 + 1e-10:
        return None
    # Only geometric roundoff at a shared edge; never a relocated point.
    w = np.clip(w, 0, 1)
    return w / w.sum()


class GeographicIndex:
    def __init__(self, coords, triangles):
        self.triangles = np.asarray(coords)[triangles]
        self.low, self.high = self.triangles.min(axis=1), self.triangles.max(axis=1)
        self.grid = defaultdict(list)
        for face, (lo, hi) in enumerate(zip(self.low, self.high)):
            for x in range(math.floor(lo[0] * 100), math.floor(hi[0] * 100) + 1):
                for y in range(math.floor(lo[1] * 100), math.floor(hi[1] * 100) + 1):
                    self.grid[x, y].append(face)

    def locate(self, point):
        if not np.all(np.isfinite(point)):
            return None
        for face in self.grid.get(tuple(math.floor(x * 100) for x in point), ()):
            if np.any(point < self.low[face] - 1e-10) or np.any(point > self.high[face] + 1e-10):
                continue
            w = barycentric(point, self.triangles[face])
            if w is not None:
                return face, w
        return None


def cell_means(edges, velocity, intervals):
    """C physical cells x D donor columns, without partial-depth renormalization."""
    edges, velocity, intervals = (np.asarray(x, float) for x in (edges, velocity, intervals))
    if edges.ndim != 2 or velocity.shape != (len(edges), edges.shape[1] - 1, 2) or intervals.ndim != 2 or intervals.shape[1] != 2:
        raise ValueError('invalid column/cell shapes')
    width = intervals[:, 1] - intervals[:, 0]
    overlap = np.maximum(0, np.minimum(edges[None, :, 1:], intervals[:, None, 1, None])
                         - np.maximum(edges[None, :, :-1], intervals[:, None, 0, None]))
    geometry = np.isfinite(edges).all(axis=1) & (np.diff(edges, axis=1) >= 0).all(axis=1)
    valid = geometry[None, :] & np.isfinite(intervals).all(axis=1)[:, None] & (width[:, None] > 0)
    valid &= np.abs(overlap.sum(axis=2) - width[:, None]) <= 1e-7
    valid &= ~np.any((overlap > 0) & ~np.isfinite(velocity).all(axis=2)[None, :], axis=2)
    values = np.einsum('cdl,dlv->cdv', overlap, np.where(np.isfinite(velocity), velocity, 0)) / width[:, None, None]
    values[~valid] = np.nan
    return values, valid


def view_bounds(edges, surface_m=2.):
    edges = np.asarray(edges, float)
    depth = edges[:, -1]
    top = np.minimum(depth, np.maximum(surface_m, edges[:, 1]))
    return np.stack((np.column_stack((edges[:, 0], depth)),
                     np.column_stack((edges[:, 0], top)), np.column_stack((edges[:, -2], depth))), axis=1)


def view_moments(edges, velocity, intervals, bounds):
    """Unnormalized measured-cell masses/model integrals under each full view."""
    edges, velocity, intervals, bounds = (np.asarray(x, float) for x in (edges, velocity, intervals, bounds))
    if (not np.isfinite(edges).all() or not np.isfinite(bounds).all() or not np.isfinite(intervals).all()
            or (np.diff(edges, axis=1) < 0).any() or (bounds[:, :, 1] <= bounds[:, :, 0]).any()
            or (intervals[:, 1] <= intervals[:, 0]).any()):
        raise ValueError('view kernels require finite ordered positive depth support')
    mass = np.zeros((len(intervals), len(edges), 3))
    moment = np.zeros((len(intervals), len(edges), 3, 2))
    for v in range(3):
        lo = np.maximum(intervals[:, None, 0], bounds[None, :, v, 0])
        hi = np.minimum(intervals[:, None, 1], bounds[None, :, v, 1])
        overlap = np.maximum(0, np.minimum(edges[None, :, 1:], hi[:, :, None]) - np.maximum(edges[None, :, :-1], lo[:, :, None]))
        width = bounds[:, v, 1] - bounds[:, v, 0]
        mass[:, :, v] = overlap.sum(axis=2) / width
        moment[:, :, v] = np.einsum('cdl,dlv->cdv', overlap, velocity) / width[None, :, None]
    return mass, moment


def measured_views(edges, velocity, intervals, obs, bounds, coefficient, point_edges=None, point_velocity=None):
    mass, moment = view_moments(edges, velocity, intervals, bounds)
    mass_cell = np.einsum('cdv,d->cv', mass, coefficient)
    coverage = mass_cell.sum(axis=0)
    observed = np.full((3, 2), np.nan)
    model = observed.copy()
    native = observed.copy()
    full = np.sum(np.asarray(bounds)[:, :, 1] - np.asarray(bounds)[:, :, 0], axis=0)
    assert np.all(full > 0) and np.all(coverage <= 1 + 1e-7), 'overlapping observed intervals or invalid kernel mass'
    supported = coverage > 1e-12
    observed[supported] = (mass_cell.T @ obs)[supported] / coverage[supported, None]
    model[supported] = np.einsum('cdvk,d->vk', moment, coefficient)[supported] / coverage[supported, None]
    if point_edges is not None:
        for v in range(3):
            if not supported[v]:
                continue
            lo = np.maximum(intervals[:, None, 0], bounds[None, :, v, 0])
            hi = np.minimum(intervals[:, None, 1], bounds[None, :, v, 1])
            overlap = np.maximum(0, np.minimum(point_edges[None, None, 1:], hi[:, :, None])
                                 - np.maximum(point_edges[None, None, :-1], lo[:, :, None]))
            density = coefficient / (bounds[:, v, 1] - bounds[:, v, 0])
            layer_mass = np.einsum('cdl,d->l', overlap, density)
            used = layer_mass > 0
            if abs(layer_mass.sum() - coverage[v]) <= 1e-7 and np.isfinite(point_velocity[used]).all():
                native[v] = (layer_mass[used] @ point_velocity[used]) / coverage[v]
    return {'coverage': coverage, 'obs': observed, 'model': model, 'native': native}


class Ladder:
    def __init__(self, root, profiles):
        self.root = root
        self.coarse = mesh.Coarse.load(root / 'evidence' / 'coarse-mesh.npz')
        self.receipts = {datetime.fromisoformat(r['valid_time_utc']).timestamp(): r for r in json.loads((PRIOR / 'evidence' / 'source-receipts.json').read_text())['fields']}
        self.cache = OrderedDict()
        self.audit = {}
        self.sigma = np.array(json.loads((root / 'evidence' / 'mesh-source-audit.json').read_text())['production_rounded_sigma'])
        self.coarse_index = GeographicIndex(np.column_stack((self.coarse.lon, self.coarse.lat)), self.coarse.tri)
        self.locations = [self.coarse_index.locate(p['point']) for p in profiles]
        first = self.hour(min(self.receipts))
        self.fine_coords = np.column_stack(((first['raw']['lon'].astype(float) + 180) % 360 - 180, first['raw']['lat']))
        self.fine_tri = first['raw']['nv'].astype(int).T - 1
        self.native_index = GeographicIndex(self.fine_coords, self.fine_tri)
        self.native_locations = [self.native_index.locate(p['point']) for p in profiles]
        self.donors = {}
        for node in np.unique(np.concatenate([self.coarse.tri[loc[0]] for loc in self.locations if loc is not None])):
            ids = np.flatnonzero(self.coarse.el_owner == node)
            if len(ids):
                weight = self.coarse.el_area[ids]
                weight = weight / weight.sum()
            else:
                ids = np.array([self.coarse.el_near[node]])
                assert ids[0] >= 0
                weight = np.ones(1)
            self.donors[int(node)] = (ids, weight)
        points = np.array([p['point'] for p in profiles])
        production_locations = mesh.Locator(self.coarse.lon, self.coarse.lat, self.coarse.tri).find(points[:, 0], points[:, 1])
        self.locator_audit = {'exhaustive_supported': sum(x is not None for x in self.locations),
                              'production_nearest12_supported': int(np.sum(production_locations >= 0)),
                              'support_disagreements': int(sum((x is not None) != (y >= 0) for x, y in zip(self.locations, production_locations)))}

    def hour(self, timestamp):
        if timestamp in self.cache:
            self.cache.move_to_end(timestamp)
            return self.cache[timestamp]
        receipt = self.receipts.get(timestamp)
        if receipt is None or not receipt['available']:
            return None
        path = PRIOR / 'originals' / receipt['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt['sha256']
        names = ('lon', 'lat', 'nv', 'h', 'zeta', 'siglev', 'u', 'v', 'wet_nodes', 'wet_cells', 'Itime', 'Itime2')
        with netcdf_file(path, mmap=False) as f:
            raw = {k: np.array(f.variables[k].data) for k in names}
            time_units = f.variables['time'].units.decode()
            assert time_units == 'days since 2013-01-01 00:00:00'
            assert f.variables['time'].time_zone == b'UTC'
            for k, expected in (('u', b'eastward_sea_water_velocity'), ('v', b'northward_sea_water_velocity')):
                assert f.variables[k].standard_name.lower() == expected and f.variables[k].units == b'meters s-1'
        clock = datetime(2013, 1, 1, tzinfo=UTC) + timedelta(days=int(raw['Itime'][0]), milliseconds=int(raw['Itime2'][0]))
        assert clock.timestamp() == timestamp
        assert np.allclose(-raw['siglev'], self.sigma[:, None], atol=1e-6)
        ul, vl = raw['u'][0].astype(float), raw['v'][0].astype(float)
        zeta = raw['zeta'][0].astype(float)
        coarse_layers = np.stack([np.column_stack((mesh.element_mean(self.coarse, u), mesh.element_mean(self.coarse, v))) for u, v in zip(ul, vl)], axis=1)
        coarse_depth = self.coarse.depth + mesh.node_mean(self.coarse, zeta)
        production_views = fields.views_of(ul, vl, fields.element_depth(self.coarse, zeta), self.coarse, self.sigma, 2.)
        mean = np.column_stack((mesh.element_mean(self.coarse, ul.mean(axis=0)), mesh.element_mean(self.coarse, vl.mean(axis=0)))).astype(np.float32)
        views = np.stack((mean, np.column_stack((production_views['u_views'][0], production_views['v_views'][0])),
                          np.column_stack((production_views['u_views'][1], production_views['v_views'][1]))), axis=1)
        output = {'raw': raw, 'layers': coarse_layers, 'depth': coarse_depth, 'views': views}
        self.audit[receipt['file']] = {'actual_time_utc': clock.isoformat(), 'sha256': receipt['sha256'],
                                     'shared_rounded_sigma': True, 'wet_cell_values': np.unique(raw['wet_cells']).tolist(),
                                     'wet_node_values': np.unique(raw['wet_nodes']).tolist()}
        self.cache[timestamp] = output
        while len(self.cache) > 3:
            self.cache.popitem(last=False)
        return output

    def at_hour(self, timestamp, pid, intervals, obs, percent_good=None, witness=False):
        n = len(intervals)
        output = {'physical': np.full((n, 2), np.nan), 'sigma': np.full((n, 2), np.nan),
                  'native_check': np.full((n, 2), np.nan), 'view': None, 'view100': None, 'full_view': np.full((3, 2), np.nan), 'witness': None,
                  'status': 'supported'}
        location, native_location = self.locations[pid], self.native_locations[pid]
        field = self.hour(timestamp)
        if field is None or location is None or native_location is None:
            output['status'] = 'missing_hour' if field is None else 'outside_coarse_or_native_mesh'
            return output
        raw = field['raw']
        cface, bary = location
        vertices = self.coarse.tri[cface]
        ids, coefficient = [], []
        for vertex, weight in zip(vertices, bary):
            if weight > 0:
                donor, area_weight = self.donors[int(vertex)]
                ids.extend(donor)
                coefficient.extend(area_weight * weight)
        ids, coefficient = np.array(ids, int), np.array(coefficient)
        assert abs(coefficient.sum() - 1) < 1e-12
        nodes = self.fine_tri[ids]
        wet = (raw['wet_cells'][0, ids] == 1) & np.all(raw['wet_nodes'][0, nodes] == 1, axis=1)
        if not wet.all():
            output['status'] = 'dry_donor'
            return output
        water = raw['h'][nodes].astype(float) + raw['zeta'][0, nodes].astype(float)
        edges = (-(water[None, :, :]) * raw['siglev'][:, nodes].astype(float)).mean(axis=2).T
        velocity = np.stack((raw['u'][0, :, ids], raw['v'][0, :, ids]), axis=-1).astype(float)
        if not np.isfinite(velocity).all() or not np.isfinite(edges).all():
            output['status'] = 'nonfinite_donor'
            return output
        averages, valid = cell_means(edges, velocity, intervals)
        good = valid.all(axis=1)
        output['physical'][good] = np.einsum('cdv,d->cv', averages[good], coefficient)
        sigma_edges = self.sigma * (field['depth'][vertices] @ bary)
        sigma_velocity = np.einsum('dlv,d->lv', field['layers'][vertices], bary)
        output['sigma'] = cell_means(sigma_edges[None, :], sigma_velocity[None, :, :], intervals)[0][:, 0]
        nface, nbary = native_location
        nnodes = self.fine_tri[nface]
        nwater = raw['h'][nnodes].astype(float) + raw['zeta'][0, nnodes].astype(float)
        nedges = (-(nwater[None, :]) * raw['siglev'][:, nnodes].astype(float)) @ nbary
        nvelocity = np.column_stack((raw['u'][0, :, nface], raw['v'][0, :, nface])).astype(float)
        output['native_check'] = cell_means(nedges[None, :], nvelocity[None, :, :], intervals)[0][:, 0]
        vedges = water.mean(axis=1)[:, None] * self.sigma[None, :]
        bounds = view_bounds(vedges)
        output['view'] = measured_views(vedges, velocity, intervals, obs, bounds, coefficient, nedges, nvelocity)
        if percent_good is not None and np.any(percent_good == 100):
            quality = percent_good == 100
            output['view100'] = measured_views(vedges, velocity, intervals[quality], obs[quality], bounds, coefficient, nedges, nvelocity)
        output['full_view'] = np.einsum('dvk,d->vk', field['views'][vertices], bary)
        # Independent analytic full-kernel mean agrees with unchanged production functions.
        _, full_moment = view_moments(vedges, velocity, np.array([[0., float(vedges.max())]]), bounds)
        direct_full = np.einsum('cdvk,d->vk', full_moment, coefficient)
        if not np.allclose(direct_full, output['full_view'], atol=3e-7, rtol=3e-7):
            raise ValueError('donor kernel does not reproduce production full view')
        if witness:
            output['witness'] = {'timestamp': timestamp, 'source_file': self.receipts[timestamp]['file'], 'coarse_face': int(cface),
                                 'coarse_vertices': vertices.tolist(), 'coarse_barycentric': bary.tolist(),
                                 'coarse_triangle_lonlat': self.coarse_index.triangles[cface].tolist(),
                                 'donor_faces': ids.tolist(), 'donor_coefficients': coefficient.tolist(),
                                 'donor_areas_m2': self.coarse.el_area[ids].tolist(), 'donor_owner_nodes': self.coarse.el_owner[ids].tolist(),
                                 'donor_centroids_lonlat': self.fine_coords[nodes].mean(axis=1).tolist(),
                                 'donor_node_water_depths_m': water.tolist(), 'donor_sigma': raw['siglev'][:, nodes].astype(float).tolist(),
                                 'donor_edges_raw_m': edges.tolist(), 'donor_edges_views_m': vedges.tolist(), 'donor_velocity_EN': velocity.tolist(),
                                 'sigma_first_edges_m': sigma_edges.tolist(), 'sigma_first_velocity_EN': sigma_velocity.tolist(),
                                 'native_face': int(nface), 'native_edges_m': nedges.tolist(), 'native_velocity_EN': nvelocity.tolist(),
                                 'view_bounds_m': bounds.tolist(), 'full_published_views_EN': output['full_view'].tolist()}
        return output
