"""Check actual Northern Gulf forecast points against the Morgan City sensor."""
import argparse
from pathlib import Path

from morgan_water import HERE, SOURCE, checked, instant, read, save
from intake_columbia import distance, original_time


def check(folder):
    import h5py
    import numpy as np

    refs = checked(folder, "fetch.jsonl")
    site = read(SOURCE)["points"]["07381600"]
    x, y = site["lon_lat"]
    nominal = instant("2026-12-01T03:00Z")
    key = "ngofs2.nc"
    assert refs[key]["url"].endswith("/ngofs2.t03z.20261201.stations.forecast.nc")
    with h5py.File(folder / key) as f:
        assert f.attrs["title"] == b"NGOFS2" and f["temp"].attrs["units"] == b"degrees_C"
        assert f["time"].attrs["units"] == b"seconds since 2019-01-01 00:00:00"
        times = f["time"][:].astype(float) + instant("2019-01-01T00:00Z")
        assert np.allclose(times, nominal + np.arange(481)*360, rtol=0, atol=1)
        assert f["temp"].shape == (481, 40, 296)
        points = []
        for i, (lat, lon) in enumerate(zip(f["lat"][:], f["lon"][:], strict=True)):
            name = f["name_station"][i].tobytes().strip().decode("ascii")
            east = (float(lon)+180) % 360 - 180
            points.append(dict(index=i, name=name, lon=east, lat=float(lat),
                               metres=round(distance(y, x, float(lat), east), 1)))
    river = read(folder / "MCGL1.json")
    assert river["lid"] == "MCGL1" and river["pedts"]["forecast"] == "HGIFF"
    return dict(receipts=refs, issued=nominal, modified=original_time(refs[key]), hours=48,
                usgs=site, nearest=min(points, key=lambda p: p["metres"]), points=points,
                river={k: river[k] for k in ("lid", "latitude", "longitude", "pedts", "name")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    report = check(parser.parse_args().folder)
    save(HERE / "agencies.json", report)
    print(report["nearest"], report["river"])
