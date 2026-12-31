"""Exact UTC vector pairs and measurement support, without a height correction."""
import sqlite3

import numpy as np

from gfs import require

# (longitude, latitude, anemometer height in metres above site elevation).
# NOAA NDBC station pages and CO-OPS MDAPI sensors checked 31 December 2026.
SITES = {
    "46013": (-123.317, 38.235, 3.8),
    "46026": (-122.838, 37.750, 4.1),
    "SFXC1": (-122.026, 38.200, 7.5),
    "9414290": (-122.46589, 37.806305, 7.37),
    "9414523": (-122.21191, 37.506813, 7.61),
    "9414750": (-122.30026, 37.771954, 6.87),
    "9414863": (-122.4000, 37.92830, 7.15),
    "9415102": (-122.1252, 38.03460, 6.4),
    "9415144": (-122.0395, 38.0560, 8.44),
}


def source_name(site):
    return "noaa-tides" if site.startswith("94") else "ndbc"


def snapshot(path):
    return sqlite3.connect(path.resolve(strict=True).as_uri()+"?mode=ro&immutable=1", uri=True)


def vectors(connection, source, site, first, stop):
    fields = {}
    for name, unit in (("wind_speed", "m/s"), ("wind_direction", "deg")):
        identifiers = connection.execute(
            "SELECT id, unit FROM series WHERE source=? AND site=? AND parameter=?",
            (source, site, name)).fetchall()
        if not identifiers:
            return {}
        require(len(identifiers) == 1 and identifiers[0][1] == unit, "unrecognized wind unit")
        fields[name] = {t: (v, q, at) for t, v, q, at in connection.execute(
            "SELECT t, value, qualifier, fetched_at FROM obs WHERE series_id=? AND t>=? AND t<? "
            "AND value IS NOT NULL ORDER BY t", (identifiers[0][0], int(first), int(stop)))}
    rows = {}
    for t, (v, code, at) in fields["wind_speed"].items():
        if t not in fields["wind_direction"]:
            continue
        deg, other_code, other_at = fields["wind_direction"][t]
        if not (np.isfinite(v) and v >= 0. and 0. <= deg <= 360.):
            continue
        if source == "nws-forecast" and (not code or code != other_code):
            continue
        angle = np.radians(deg)
        rows[t] = dict(u=float(-v*np.sin(angle)), v=float(-v*np.cos(angle)),
                       qualifier=code, fetched=max(at, other_at))
    return rows


def nearest(reach, site):
    lon, lat, _ = SITES[site]
    g = reach.geometry
    a = np.radians(np.asarray(g["lat"])-lat)
    b = np.radians(np.asarray(g["lon"])-lon)
    hav = np.sin(a/2)**2 + np.cos(np.radians(lat))*np.cos(np.radians(g["lat"]))*np.sin(b/2)**2
    k = np.argmin(hav)
    return int(k), float(2*6371000.*np.arcsin(np.sqrt(hav[k])))


def stats(u, v):
    if not len(u):
        return dict(pairs=0)
    require(u.shape == v.shape and np.isfinite(u).all() and np.isfinite(v).all(), "invalid pair")
    a, b = np.linalg.norm(u, axis=1), np.linalg.norm(v, axis=1)
    moving = (a > 1.) & (b > 1.)
    degrees = None
    if moving.any():
        e = np.arctan2(u[:, 1], u[:, 0]) - np.arctan2(v[:, 1], v[:, 0])
        degrees = float(np.degrees(np.angle(np.mean(np.exp(1j*e[moving])))))
    return dict(pairs=len(u), vector_rmse=float(np.sqrt(np.mean(np.sum((u-v)**2, axis=1)))),
                speed_rmse=float(np.sqrt(np.mean((a-b)**2))), speed_bias=float(np.mean(a-b)),
                moving=int(moving.sum()), direction_bias_deg=degrees,
                component_r=[float(np.corrcoef(s, t)[0, 1]) if len(a)>1 and s.std() and t.std()
                             else None for s, t in zip(u.T, v.T, strict=True)])
