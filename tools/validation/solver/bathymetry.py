"""A flooded island's measured bed, from DWR's single-beam soundings
(ref:dwr2018franks): the soundings averaged in square bins on DWR's server,
the bins' centres turned to longitude and latitude, depths to metres.

DWR's soundings are in California State Plane zone III and NAVD88, both in
US feet. The bins' centres are turned to longitude and latitude by a plane
fitted to soundings the server gives in both (a few km across, the plane is
within a metre; the residual is printed and kept).

usage: bathymetry.py NAME LAYER_URL OUT_JSON --reference KEY [--bin M]
e.g.   bathymetry.py franks_tract https://gis.water.ca.gov/arcgis/rest/services/Elevation/i06_SingleBeam_Bathymetry/FeatureServer/27 regions/sf-bay-delta/bathymetry/franks_tract.json --reference dwr2018franks
"""

from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

US_FT = 1200 / 3937  # m per US survey foot
AGENT = "fdmr-runner/0.1"


def query(url: str, op: str = "/query", **params) -> dict:
    q = urllib.parse.urlencode({**params, "f": "json"})
    req = urllib.request.Request(f"{url}{op}?{q}", headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    if "error" in d:
        raise RuntimeError(d["error"])
    return d


def bins(url: str, size_ft: float, field: str = "Z") -> list:
    """The soundings' mean per bin, a strip of the survey at a time (each
    strip's bins fit one reply, so the server never pages a grouping)."""
    stats = json.dumps([
        {"statisticType": t, "onStatisticField": f, "outStatisticFieldName": o}
        for t, f, o in (("avg", field, "z"), ("count", field, "n"), ("avg", "X", "x"), ("avg", "Y", "y"))
    ])
    span = query(url, where="1=1", outStatistics=json.dumps([
        {"statisticType": t, "onStatisticField": f, "outStatisticFieldName": f"{f}_{t}"}
        for f in ("X", "Y") for t in ("min", "max")
    ]))["features"][0]["attributes"]
    rows = int((span["Y_max"] - span["Y_min"]) / size_ft) + 1
    cols = max(1, 1500 // rows)  # bins per strip, at most 1500 per reply
    group = f"FLOOR(X/{size_ft:.4f}),FLOOR(Y/{size_ft:.4f})"
    out = []
    k = int(span["X_min"] // size_ft)
    while k * size_ft <= span["X_max"]:
        lo, hi = k * size_ft, (k + cols) * size_ft
        d = query(url, where=f"X >= {lo:.4f} AND X < {hi:.4f}", outStatistics=stats,
                  groupByFieldsForStatistics=group)
        if d.get("exceededTransferLimit"):
            raise RuntimeError("a strip's bins did not fit one reply")
        out += [f["attributes"] for f in d["features"]]
        k += cols
    return out


def plane(url: str) -> tuple:
    """Longitude and latitude as planes in State Plane X and Y, fitted to
    soundings spread over the survey, with the fit's largest residual, m."""
    ids = query(url, where="1=1", outStatistics=json.dumps([
        {"statisticType": t, "onStatisticField": "OBJECTID", "outStatisticFieldName": f"id_{t}"} for t in ("min", "max")
    ]))["features"][0]["attributes"]
    pick = np.linspace(ids["id_min"], ids["id_max"], 400).astype(int)
    d = query(url, objectIds=",".join(map(str, pick)), outFields="X,Y", outSR=4326)
    xy = np.array([[f["attributes"]["X"], f["attributes"]["Y"], 1.0] for f in d["features"]])
    ll = np.array([[f["geometry"]["x"], f["geometry"]["y"]] for f in d["features"]])
    coef, *_ = np.linalg.lstsq(xy, ll, rcond=None)
    r = xy @ coef - ll
    resid = float(np.max(np.hypot(r[:, 0] * 87_700, r[:, 1] * 111_000)))
    return coef, resid, len(ll)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("url")
    ap.add_argument("out", type=Path)
    ap.add_argument("--bin", type=float, default=50.0, help="bin size, m")
    ap.add_argument("--field", default="Z", help="the field holding the bed's elevation, NAVD88 US ft (Z; Corrected_Depth in DWR's 2016 Clifton Court survey)")
    ap.add_argument("--reference", required=True, help="the survey's key in references.toml")
    a = ap.parse_args()
    meta = query(a.url, "")
    coef, resid, n_fit = plane(a.url)
    raw = bins(a.url, a.bin / US_FT, a.field)
    xy = np.array([[b["x"], b["y"], 1.0] for b in raw])
    ll = xy @ coef
    pts = [[round(float(lon), 6), round(float(lat), 6), round(b["z"] * US_FT, 3), int(b["n"])]
           for (lon, lat), b in zip(ll, raw)]
    z = np.array([p[2] for p in pts])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps({
        "name": a.name,
        "source": meta.get("name"),
        "url": a.url,
        "reference": a.reference,
        "field": a.field,
        "datum": "NAVD88, m (DWR's US feet converted)",
        "bin_m": a.bin,
        "soundings": int(sum(p[3] for p in pts)),
        "plane_fit": {"points": n_fit, "max_residual_m": round(resid, 2)},
        "columns": ["lon", "lat", "bed_m", "soundings"],
        "bins": pts,
    }, separators=(",", ":")))
    print(f"{a.name}: {len(pts)} bins of {a.bin:g} m from {sum(p[3] for p in pts)} soundings; "
          f"bed median {np.median(z):.2f} m, 5-95% {np.percentile(z, 5):.2f} to {np.percentile(z, 95):.2f}; "
          f"plane fit residual {resid:.2f} m over {n_fit} points")


if __name__ == "__main__":
    main()
