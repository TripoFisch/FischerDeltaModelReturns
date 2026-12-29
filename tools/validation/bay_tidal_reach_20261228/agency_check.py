"""Keep alternative station coordinates and possible cross-checks independent."""

import hashlib
import json

import numpy as np
import rasterio
from shapely.geometry import Point

from flow_truth import ROOT, TRANSFORM, channels
from replay_tide import HERE, save

# US Bureau of Reclamation, Bay-Delta Flow & Water Quality Monitoring Network.
URL = "https://www.usbr.gov/mp/bdo/flow-wq-monitoring.html"
RECLAMATION = {
    "HOL": (-121.582, 38.01639),
    "MDM": (-121.533, 37.94278),
    "OBI": (-121.571, 37.97),
    "OH4": (-121.569, 37.89111),
    "TSL": (-121.686, 38.10333),
    "VCU": (-121.53, 37.87083),
}


def compare():
    data = json.loads((HERE / "support.json").read_text())
    axes = channels()
    rows = {}
    with rasterio.open(
        "zip://" + str(ROOT / "dem.zip") + "!dem_delta_10m_20250312.tif"
    ) as dem:
        for c, r in data.items():
            s = r["site"]
            if s not in RECLAMATION:
                continue
            p = np.array(TRANSFORM(*r["gauge"]))
            q = np.array(TRANSFORM(*RECLAMATION[s]))
            _, axis = axes[int(c)]
            h = next(dem.sample([q]))[0]
            assert np.isfinite(h) and abs(h) < 200
            rows[s] = {
                "original": r["gauge"],
                "published": RECLAMATION[s],
                "separation": np.linalg.norm(p - q),
                "along_shift": axis.project(Point(q)) - axis.project(Point(p)),
                "distance_from_axis": axis.distance(Point(q)),
                "bed": [r["bed"], float(h)],
            }
    meta = {}
    for f in sorted([*ROOT.glob("ec-*.json"), *ROOT.glob("meta-*.json")]):
        z = f.read_bytes()
        d = json.loads(z)
        assert not any(e["rel"] == "next" for e in d["links"])
        meta[f.name] = {
            "rows": len(d["features"]),
            "sha256": hashlib.sha256(z).hexdigest(),
        }
    assert len(meta) == 10
    save("agency-comparison.json", {"source": URL, "sites": rows, "files": meta})
    for s, r in rows.items():
        print(s, round(r["separation"]), round(r["along_shift"]), np.round(r["bed"], 2))


if __name__ == "__main__":
    compare()
