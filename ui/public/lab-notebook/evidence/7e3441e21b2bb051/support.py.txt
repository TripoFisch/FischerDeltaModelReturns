"""Count potential support. Do not equate surface radar with depth means."""
from pathlib import Path
import json
import numpy as np

from sources import digest, require

# NOAA CO-OPS deployments checked on 31 December. Verify replacement and bin
# metadata again before any scoring attempt. No out-of-mesh substitution.
METERS = {"s06010": (-122.12525, 38.03463), "s08010": (-122.42233, 37.91625),
          "s09010": (-122.34434, 37.80820), "s10010": (-122.34775, 37.80097)}
META = "https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/"


def locate(ll_triangles, coords):
    """Strictly interior points on the actual mesh, without triangulating gaps."""
    a = ll_triangles
    inverse = np.linalg.inv(np.stack((a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=2))
    result = np.full(len(coords), -1, dtype=int)
    lo, hi = a.min(axis=(0, 1)), a.max(axis=(0, 1))
    for i in np.flatnonzero(((coords > lo) & (coords < hi)).all(axis=1)):
        s, t = np.einsum("cij,cj->ci", inverse, coords[i]-a[:, 0]).T
        hits = np.flatnonzero((s > 0.) & (t > 0.) & (s+t < 1.))
        if len(hits) == 1:
            result[i] = hits[0]
    return result


def grid(directory, patch, cell_lonlat, times, after):
    counts = []
    for path in sorted(Path(directory).glob("hfradar*.npz")):
        status = path.with_suffix(".status.json")
        require(status.is_file(), "missing radar metadata")
        provenance = json.loads(status.read_bytes())
        with np.load(path, allow_pickle=False) as record:
            x, y = np.meshgrid(record["lon"], record["lat"])
            coords = np.column_stack((x.ravel(), y.ravel()))
            t = record["t"]
            inside = locate(cell_lonlat, coords)
            require(np.isfinite(t).all() and np.all(np.diff(t) > 0), "invalid times")
            pair = np.isfinite(record["u"]) & np.isfinite(record["v"])
            require(pair.shape == (len(t), *x.shape), "grid layout")
            pair = pair.reshape((len(t), -1))
            equal = np.isin(t, times) & (t > after)
            provider = str(record["provider"]) if "provider" in record else "legacy"
            counts_by_zone = {}
            for label, criterion in [("deep", patch.rest > 4.), ("shoal", patch.rest <= 4.)]:
                where = (inside >= 0) & criterion[inside]
                possible = pair[:, where]
                counts_by_zone[label] = dict(points_inside=int(where.sum()),
                    points_with_pairs=int(possible.any(axis=0).sum()),
                    paired_vectors=int(possible.sum()), hours_paired=int(possible.any(axis=1).sum()),
                    paired_at_forecast_times=int(possible[equal].sum()))
            counts.append(dict(file=path.name, source=provider, dataset=str(record["dataset"]),
                               status=provenance.get("status"), status_digest=digest(status),
                               sha256=digest(path), start=int(t[0]), last=int(t[-1]),
                               times=int(len(t)), coincident_hours=int(equal.sum()), **counts_by_zone))
    require(len(counts) > 0, "missing radar inventory")
    return counts


def inspect_support(reach, patch, locations, times, receipt):
    g = reach.geometry
    coordinates = np.column_stack((g["lon"], g["lat"]))[patch.nodes][patch.tri]
    where = locate(coordinates, np.asarray(list(METERS.values())))
    sensors = {key: {"position": METERS[key],
                     "metadata": META + key + ".json?expand=bins",
                     "carrier_cell": int(patch.cells[k]) if k >= 0 else None}
               for key, k in zip(METERS, where, strict=True)}
    requested = set(times)
    available = {time for (kind, _), day in reach.days.items() if kind == "views"
                 for time in day.layout.times if time in requested}
    return dict(ports=sensors, radar=grid(locations, patch, coordinates, times, receipt["saved_at"]),
                surface_view_hours_in_source=len(available),
                source_surface_m=reach.entry["views"]["surface_m"],
                surface_support="Check only. Surface vectors cannot validate a depth mean.")
