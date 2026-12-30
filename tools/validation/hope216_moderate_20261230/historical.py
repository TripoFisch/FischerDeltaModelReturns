"""Independent stage and discharge brackets on previously studied earlier images."""

from datetime import datetime
from pathlib import Path
import sys
import numpy as np
from archives import BASE, read, digest, emit, acquire, packet
from california import ZONES, both

OLD = (1998, 2006, 2011)
FOLDER = Path(sys.argv[2])
LIFT = BASE.parent / "delta_flood_lift_20261230"
DRAIN = BASE.parent / "delta_flood_drainage_20261230"


def raster(row, folder, name, frame):
    path = folder / (row["id"] + ("" if name == "qa_pixel" else "-" + name) + ".npz")
    if not path.exists():
        return None, None
    with np.load(path, allow_pickle=False) as f:
        a = f["qa"]
        assert (
            a.shape == (181, 181)
            and a.dtype == np.uint16
            and f["transform"].tolist() == frame
        )
    return a[57:123, 40:140], digest(path)


def files():
    setup = read(LIFT / "sources.json")
    follow = read(DRAIN / "sources.json")["photos"]
    dates = {}
    for y in OLD:
        prior = setup[str(y)]
        location = FOLDER / "floodlift"
        if y != 2011:
            location = location / str(y)
        for p, h in prior["sha256"].items():
            assert digest(location / p) == h
        daily = {}
        for f in read(location / "gauge.json")["features"]:
            p = f["properties"]
            assert (
                p["approval_status"] == "Approved" and p["unit_of_measure"] == "ft^3/s"
            )
            if p["value"] != None:
                daily[p["time"]] = float(p["value"]) * 0.3048**3
        for item in read(location / "catalog.json")["features"]:
            id = item["id"]
            t = datetime.fromisoformat(item["properties"]["datetime"])
            day = t.date().isoformat()
            if not (id.startswith("LT05") or (id.startswith("LE07") and y != 1998)):
                continue
            assert t.year == y and t.month <= 5 and day not in dates
            folder = location if id.startswith("LT05") else FOLDER / "flooddrainage"
            valid, proof = raster(item, folder, "qa_pixel", setup["grid"]["affine"])
            assert valid is not None
            if id.startswith("LT05"):
                record = prior["images"][day]
                assert id == record["id"] and proof in record.values()
            else:
                assert (
                    id == follow[day]["scene"]
                    and proof == follow[day]["sha256"]["qa_pixel"]
                )
            ok = (valid & 59) == 0
            if ok.mean() < 0.65:
                continue
            labels = dict(qa=(ok, (valid & 128) != 0))
            flags = {"qa_pixel": proof}
            reflect = {}
            joint = ok.copy()
            for band in ["green", "nir08", "swir16", "qa_radsat"]:
                data, receipt = raster(item, folder, band, setup["grid"]["affine"])
                if data is None:
                    break
                flags[band] = receipt
                if band == "qa_radsat":
                    joint &= data == 0
                else:
                    desc = item["assets"][band]["raster:bands"][0]
                    assert (
                        desc["scale"] == 0.0000275
                        and desc["offset"] == -0.2
                        and desc["nodata"] == 0
                    )
                    joint &= data != 0
                    reflect[band] = data * 0.0000275 - 0.2
            if len(flags) == 5:
                g = reflect["green"]
                for key in ("nir08", "swir16"):
                    joint &= g + reflect[key] > 0.0001
                labels["spectral"] = (joint, g > reflect["swir16"])
            dates[day] = dict(
                item=id,
                utc=t.isoformat(),
                daily=daily.get(day),
                checks=flags,
                labels=labels,
            )
    return dict(sorted(dates.items()))


def run():
    data = files()
    receipt = dict(
        source={
            k: digest(directory / "sources.json")
            for k, directory in [("Landsat5", LIFT), ("Landsat7", DRAIN)]
        },
        scenes={},
    )
    for day, item in data.items():
        t = datetime.fromisoformat(item["utc"])
        info = dict(item)
        masks = info.pop("labels")
        info["support"] = {
            k: [int(a.sum()), int((a & b).sum())] for k, (a, b) in masks.items()
        }
        if day.endswith("05-31"):
            info["missing"] = "No overpass-day request beyond end of May"
            receipt["scenes"][day] = info
            continue
        raw, src = packet(day, OLD)
        info.update(station=src, clocks={k: both(t, raw, v) for k, v in ZONES.items()})
        r = info["clocks"]["standard"]
        print(
            day,
            item["item"][:4],
            len(masks),
            r["supported"],
            round(r.get("stage", -1), 2),
            round(r.get("discharge", -1), 2),
            round(item["daily"] or -1, 2),
        )
        receipt["scenes"][day] = info
    return receipt


if __name__ == "__main__":
    if "fetch" in sys.argv:
        acquire([k for k in sorted(files()) if not k.endswith("05-31")], OLD)
    elif "inspect" in sys.argv:
        print(len(files()))
    else:
        emit(run(), "older")
