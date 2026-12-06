"""Historical native-face, physical-depth and actual-time support operator."""
import hashlib
import math
from collections import OrderedDict, defaultdict
from datetime import UTC, datetime, timedelta

import numpy as np
from scipy.io import netcdf_file

EPOCH = datetime(2013, 1, 1, tzinfo=UTC)
HOUR = 3600
BRANCHES = ('native', 'uniform', 'minus30min', 'plus30min', 'east25m', 'west25m', 'north25m', 'south25m')
STATUS = ('supported', 'missing_source', 'outside_mesh', 'dry', 'depth', 'invalid_layer')


def barycentric(point, triangle):
    a, b, c = np.asarray(triangle, dtype=float)
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if not np.isfinite(den) or den == 0 or not np.all(np.isfinite(point)):
        return None
    x, y = point
    wa = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / den
    wb = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / den
    weights = np.array([wa, wb, 1 - wa - wb])
    return weights if np.min(weights) >= -1e-10 and np.max(weights) <= 1 + 1e-10 else None


def layer_average(edges, velocity, intervals):
    """No extrapolation: invalid/full-depth failures have explicit per-cell status."""
    edges = np.asarray(edges, dtype=float)
    velocity = np.asarray(velocity, dtype=float)
    intervals = np.asarray(intervals, dtype=float).reshape(-1, 2)
    result = np.full((len(intervals), 2), np.nan)
    status = np.full(len(intervals), 4, dtype=np.uint8)
    if (edges.ndim != 1 or velocity.shape != (len(edges) - 1, 2)
            or not np.all(np.isfinite(edges)) or np.any(np.diff(edges) < 0)):
        return result, status
    width = intervals[:, 1] - intervals[:, 0]
    overlap = np.maximum(0, np.minimum(edges[1:], intervals[:, 1, None])
                         - np.maximum(edges[:-1], intervals[:, 0, None]))
    coverage = (np.all(np.isfinite(intervals), axis=1) & (width > 0)
                & (np.abs(overlap.sum(axis=1) - width) <= 1e-7))
    finite = np.all(np.isfinite(velocity), axis=1)
    valid = coverage & ~np.any((overlap > 0) & ~finite, axis=1)
    status[coverage & ~valid] = 5
    # Unused nonfinite layers must not poison supported cells (NaN * 0 is NaN).
    result[valid] = (overlap[valid] @ np.where(np.isfinite(velocity), velocity, 0)) / width[valid, None]
    status[valid] = 0
    return result, status


def temporal_pair(low, high, fraction):
    """A model value requires finite support at both actual bracketing times."""
    if not np.isfinite(fraction) or not 0 <= fraction <= 1:
        raise ValueError('time fraction must be within actual brackets')
    low, high = np.asarray(low, float), np.asarray(high, float)
    if low.shape != high.shape:
        raise ValueError('bracket shapes differ')
    result = np.full(low.shape, np.nan)
    valid = np.all(np.isfinite(low) & np.isfinite(high), axis=-1)
    result[valid] = (1 - fraction) * low[valid] + fraction * high[valid]
    return result


def decompose(obs, predicted):
    """Exact profile vector-error MSE = mean-error energy + residual-shape energy."""
    err = np.asarray(predicted, float) - np.asarray(obs, float)
    if err.ndim != 2 or err.shape[1] != 2 or not len(err) or not np.all(np.isfinite(err)):
        raise ValueError('decomposition needs nonempty common finite vectors')
    bulk = err.mean(axis=0)
    return float(np.mean(np.sum(err * err, axis=1))), float(bulk @ bulk), float(np.mean(np.sum((err - bulk) ** 2, axis=1)))


def offset_point(point, east_m=0, north_m=0):
    """Frozen local spherical metric; a sensitivity probe, not GPS uncertainty."""
    lon, lat = point
    degrees_per_m = 180 / (math.pi * 6371000)
    return np.array([lon + east_m * degrees_per_m / math.cos(math.radians(lat)), lat + north_m * degrees_per_m])


class NativeFields:
    def __init__(self, root, receipts):
        self.root = root
        self.receipts = {datetime.fromisoformat(r['valid_time_utc']).timestamp(): r for r in receipts}
        self.cache = OrderedDict()
        self.attributes = {}
        self.geometry_digest = None
        self.grid = defaultdict(list)
        self.failures = []
        available = next(r for r in receipts if r['available'])
        self.get(datetime.fromisoformat(available['valid_time_utc']).timestamp())

    def get(self, timestamp):
        if timestamp in self.cache:
            self.cache.move_to_end(timestamp)
            return self.cache[timestamp]
        receipt = self.receipts.get(timestamp)
        if receipt is None or not receipt['available']:
            return None
        path = self.root / 'originals' / receipt['file']
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != receipt['sha256'] or path.stat().st_size != receipt['bytes']:
            raise ValueError('original source hash mismatch')
        names = ('lon', 'lat', 'nv', 'h', 'zeta', 'siglev', 'u', 'v', 'Itime', 'Itime2', 'wet_nodes', 'wet_cells')
        with netcdf_file(path, mmap=False) as f:
            data = {k: np.array(f.variables[k].data) for k in names}
            attrs = {k: {a: v.decode('utf8', 'replace') if isinstance(v, bytes) else str(v)
                         for a, v in f.variables[k]._attributes.items()} for k in ('time', 'u', 'v', 'h', 'zeta', 'siglev')}
        if attrs['time'].get('units') != 'days since 2013-01-01 00:00:00' or attrs['time'].get('time_zone') != 'UTC':
            raise ValueError('unadmitted model clock')
        decoded = EPOCH + timedelta(days=int(data['Itime'].ravel()[0]), milliseconds=int(data['Itime2'].ravel()[0]))
        if decoded.timestamp() != timestamp:
            raise ValueError('archive filename and actual source time disagree')
        for k, name in (('u', 'eastward_sea_water_velocity'), ('v', 'northward_sea_water_velocity')):
            if attrs[k].get('standard_name', '').lower() != name or attrs[k].get('units') != 'meters s-1':
                raise ValueError('unadmitted vector units or component basis')
        h = hashlib.sha256()
        for k in ('lon', 'lat', 'nv', 'h', 'siglev'):
            h.update(data[k].tobytes())
        geometry_digest = h.hexdigest()
        if self.geometry_digest is None:
            self.geometry_digest = geometry_digest
            self.vertices = data['nv'].astype(int).T - 1
            self.coords = np.column_stack(((data['lon'].astype(float) + 180) % 360 - 180, data['lat']))
            self.triangles = self.coords[self.vertices]
            self.bboxlo, self.bboxhi = self.triangles.min(axis=1), self.triangles.max(axis=1)
            for face, (lo, hi) in enumerate(zip(self.bboxlo, self.bboxhi)):
                for x in range(math.floor(lo[0] * 100), math.floor(hi[0] * 100) + 1):
                    for y in range(math.floor(lo[1] * 100), math.floor(hi[1] * 100) + 1):
                        self.grid[x, y].append(face)
        elif geometry_digest != self.geometry_digest:
            raise ValueError('native geometry changed within fixed-mesh comparison')
        self.attributes[receipt['file']] = {'decoded_valid_time_utc': decoded.isoformat(), 'attributes': attrs, 'geometry_sha256': geometry_digest,
                                            'wet_cell_values': np.unique(data['wet_cells']).tolist(), 'wet_node_values': np.unique(data['wet_nodes']).tolist()}
        self.cache[timestamp] = data
        while len(self.cache) > 4:
            self.cache.popitem(last=False)
        return data

    def locate(self, point):
        if not np.all(np.isfinite(point)):
            return None
        key = tuple(math.floor(x * 100) for x in point)
        for face in self.grid.get(key, ()):
            if np.any(point < self.bboxlo[face] - 1e-10) or np.any(point > self.bboxhi[face] + 1e-10):
                continue
            weights = barycentric(point, self.triangles[face])
            if weights is not None:
                return face, weights
        return None

    def at_hour(self, timestamp, location, intervals):
        n = len(intervals)
        missing = np.full((n, 2), np.nan)
        field = self.get(timestamp)
        if field is None:
            return missing, missing.copy(), np.full(n, 1, np.uint8), None
        if location is None:
            return missing, missing.copy(), np.full(n, 2, np.uint8), None
        face, weights = location
        nodes = self.vertices[face]
        if field['wet_cells'][0, face] != 1 or np.any(field['wet_nodes'][0, nodes] != 1):
            return missing, missing.copy(), np.full(n, 3, np.uint8), None
        h = field['h'][nodes].astype(float)
        zeta = field['zeta'][0, nodes].astype(float)
        sigma = field['siglev'][:, nodes].astype(float)
        edges = (-(h + zeta)[None, :] * sigma) @ weights
        vel = np.column_stack((field['u'][0, :, face], field['v'][0, :, face])).astype(float)
        values, status = layer_average(edges, vel, intervals)
        full, _ = layer_average(edges, vel, [[edges[0], edges[-1]]])
        uniform = np.broadcast_to(full, values.shape).copy()
        uniform[status != 0] = np.nan
        witness = {'timestamp': timestamp, 'face': int(face), 'nodes': nodes.tolist(), 'triangle': self.triangles[face].tolist(),
                   'weights': weights.tolist(), 'h': h.tolist(), 'zeta': zeta.tolist(), 'sigma': sigma.tolist(),
                   'edges': edges.tolist(), 'velocity': vel.tolist(), 'source_file': self.receipts[timestamp]['file']}
        return values, uniform, status, witness

    def predict(self, timestamp, point, intervals, witnesses=False):
        hour = math.floor(timestamp / HOUR) * HOUR
        fraction = (timestamp - hour) / HOUR
        location = self.locate(point)
        low, low_uniform, low_status, lw = self.at_hour(hour, location, intervals)
        high, high_uniform, high_status, hw = self.at_hour(hour + HOUR, location, intervals)
        status = np.where(low_status != 0, low_status, high_status)
        value = temporal_pair(low, high, fraction)
        uniform = temporal_pair(low_uniform, high_uniform, fraction)
        slope5s = np.linalg.norm(high - low, axis=1) * (5 / HOUR)
        witness = {'point': np.asarray(point).tolist(), 'timestamp': timestamp, 'fraction': fraction, 'low': lw, 'high': hw} if witnesses else None
        return value, uniform, slope5s, status, witness
