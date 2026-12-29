"""Rhône and Saône, three days. Independently map four probes to survey discharge.

Pouchoulin et al. (2020), Table 1, methods and archived export headers.
No author script is executed. All offsets, signs and international units explicit.
"""

from junction_archive import here, D
import numpy as np, pandas as pd, json, zipfile, re, hashlib, io
from scipy.interpolate import interp1d
from scipy.spatial import cKDTree
from functools import lru_cache

# March, May, October: W,H,U, Q large and small rivers, EC (published table)
# and EC (archived source scripts), alternative density contrasts.
labels = ["mars", "mai", "octobre"]
INFO = dict(
    mars=(274, 9.23, 0.601, 904, 694, 560, 680, 580, 680, -6.21e-5),
    mai=(275, 9.01, 0.627, 855, 768, 475, 740, 480, 740, 3.18e-4),
    octobre=(270, 9.39, 0.096, 164, 92, 480, 980, 487, 1044, -4.69e-5),
)
DIST = {1: 0, 2: 200, 3: 600, 4: 1100, 45: 1600, 5: 2200, 6: 3000}
offset = dict(mars=15, mai=-120, octobre=-170)
site_hour = dict(mars=10, mai=9, octobre=10)
station = [81, 82, 84, 91]


def source():
    p = D / "lyon.zip"
    book = json.loads((here / "junction-source.json").read_bytes())["lyon"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == book["sha256"]
    return zipfile.ZipFile(p)


def part(z, k):
    [path] = [t for t in z.namelist() if t.endswith("/" + k)]
    return z.read(path)


def meters(z, typ):
    files = {
        "mars": "confluence 0803-",
        "mai": "confluenceRS1705-",
        "octobre": "RS_oct",
    }
    sensors = {}
    for n in station:
        a = part(z, files[typ] + str(n) + ".tab").decode("latin1").splitlines()
        unit = a[3].split("\t")[1]
        pressure = {
            "Pressure (bar)": 1.0,
            "Pressure (inHg)": 0.03386389,
            "Pressure (mbar)": 0.001,
        }[unit]
        assert "EC (uS 25C)" in a[3]
        t = pd.read_csv(
            io.StringIO("\n".join(a[4:])),
            header=None,
            sep="\t",
            usecols=[0, 1, 2, 4],
            names=["time", "bar", "temperature", "ec"],
        )
        dt = pd.to_datetime(t.time, format="%d/%m/%Y %H:%M:%S.%f")
        survey = {"mars": "2018-03-08", "mai": "2018-05-17", "octobre": "2018-10-09"}[
            typ
        ]
        take = dt.dt.normalize() == pd.Timestamp(survey)
        assert (~take).sum() == (3 if typ == "mars" and n == 84 else 0)
        t = t[take].reset_index(drop=True)
        dt = dt[take]
        assert (
            dt.iloc[0].hour == 10 and dt.iloc[0].minute == 0 and dt.iloc[0].second == 0
        )
        assert dt.diff().iloc[1:].dt.total_seconds().eq(1).all()
        t["bar"] *= pressure
        sensors[n] = t
    atmosphere = np.nanmean(
        np.array([v.bar.to_numpy()[9:1000] for v in sensors.values()])
    )
    assert 0.90 < atmosphere < 1.10
    for n, v in sensors.items():
        v["depth"] = (v.bar - atmosphere) * 1.0e5 / 9810.0
    return sensors, atmosphere


def adcp(z, fn):
    raw = part(z, fn)
    x = np.loadtxt(io.BytesIO(raw), skiprows=1, usecols=[4, 5, 6, 7, 8, 9, 14])
    t = x[:, :4] @ np.array([3600.0, 60.0, 1.0, 0.01])
    filt = (abs(x[:, 4] - 45.72) < 0.25) & (abs(x[:, 5] - 4.82) < 0.15)
    geo = x[:, [5, 4]] * np.array([111320 * np.cos(np.deg2rad(45.72)), 111132.0])
    return t, geo, x[:, 6], filt


def crossings(z, s):
    month = s.split("_")[0]
    section = int(re.search(r"section_?(\d+)", s)[1])
    t = part(z, s).decode("latin1")
    [lag] = re.findall(r"^delta_t\s*=\s*(-?\d+)", t, re.M)
    assert int(lag) == offset[month]
    names = [
        q.split(chr(92))[-1].split("'")[0]
        for q in t.splitlines()
        if "filename" in q and "TXT" in q and not q.lstrip().startswith("%")
    ]
    base = [n for n in names if "_test_export_ASC" in n]
    [d] = [n for n in names if "debit" in n]
    coord = d.replace("_debit", "_test_export")
    assert coord in base
    discharge = np.loadtxt(io.BytesIO(part(z, d)), skiprows=1)
    _, pos, _, mask = adcp(z, coord)
    if month == "mars" and section == 5:
        assert len(discharge) + 1 == len(mask) and discharge[0] > 0
        discharge = np.r_[0.0, discharge]
    assert len(discharge) == len(mask)
    # Principal transect direction points east. On this southbound reach
    # the Saône joins on the west bank.
    centre = pos[mask].mean(0)
    _, _, axes = np.linalg.svd(pos[mask] - centre, full_matrices=False)
    direction = axes[0] * np.sign(axes[0, 0])
    assert direction[0] > 0.5
    x = (pos[mask] - centre) @ direction
    q = discharge[mask] / discharge[-1]
    if np.corrcoef(x, q)[0, 1] < 0:
        q = 1.0 - q
    ix = np.argsort(x)
    # River profile from measured discharge. Pooled short excursions are
    # collapsed to a monotone envelope. Keep raw retreat diagnostic.
    q = q[ix]
    x = x[ix]
    monotone = np.clip(np.maximum.accumulate(q), 0.0, 1.0)
    x2, ix = np.unique(x, return_index=True)
    q2 = monotone[ix]
    assert q2[-1] - q2[0] > 0.85
    stats = dict(
        month=month,
        section=section,
        metres=DIST[section],
        angle=float(np.degrees(np.arccos(direction[0]))),
        span=np.ptp(x),
        range_q=np.ptp(q),
        discharge=abs(discharge[-1]),
        signed=discharge[-1],
        dQ=np.max(abs(q - monotone)),
        reference=coord,
    )
    tracks = []
    for a, key in enumerate(base):
        tt, pp, b, good = adcp(z, key)
        # Convert script's one-based CTD row to zero-based seconds.
        clock = tt - 3600 * site_hour[month] + offset[month] - 1.0
        filt = good & np.isfinite(b) & (b > 0.05) & (b < 40)
        assert filt.sum() > 5
        t, j = np.unique(clock[filt], return_index=True)
        h = b[filt][j]
        xx = (pp[filt][j] - centre) @ direction
        steps = np.arange(int(np.ceil(min(t))), int(np.floor(max(t))) + 1)
        i = np.searchsorted(t, steps).clip(1, len(t) - 1)
        steps = steps[t[i] - t[i - 1] <= 5]
        station_x = np.interp(steps, t, xx)
        volume = np.interp(station_x, x2, q2, left=np.nan, right=np.nan)
        direction_x = np.sign(xx[-1] - xx[0])
        tracks.append(
            (key, steps, volume, np.interp(steps, t, h), direction_x, np.ptp(xx))
        )
    return stats, tracks


def frames():
    z = source()
    rows = []
    for month in labels:
        sensor, atm = meters(z, month)
        print(month, len(sensor[81]), round(atm, 4), flush=True)
        for name in sorted(
            q.split("/")[-1]
            for q in z.namelist()
            if re.search("/" + month + "_section_?[0-9]+.m$", q)
        ):
            stats, tracks = crossings(z, name)
            for k, (path, t, q, height, side, span) in enumerate(tracks):
                rows.append(
                    dict(
                        **stats,
                        source=path,
                        leg=k,
                        span_leg=span,
                        start=t[0],
                        end=t[-1],
                        east=side,
                        supported=np.isfinite(q).sum(),
                        coverage=np.nanmax(q) - np.nanmin(q),
                        atmosphere=atm,
                    )
                )
                yield month, stats, k, t, q, height, side, sensor
    pd.DataFrame(rows).to_csv(here / "lyon-crossings.csv", index=False)


if __name__ == "__main__":
    for m, a, k, t, q, h, s, d in frames():
        assert t.min() >= 5 and t.max() + 5 < len(d[81])
        if not k:
            print(
                a["section"],
                round(a["discharge"]),
                round(a["span"]),
                round(a["dQ"], 2),
                np.nanmin(q),
                np.nanmax(q),
            )
