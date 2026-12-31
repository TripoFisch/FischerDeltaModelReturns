"""Compare model transport corrections with independent current bins, in cm/s."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from ports import SITES


def observations(folder, station):
    """Keep paired speed and direction in a single bin. Never fill sensor gaps."""
    data, files = {}, {}
    b = SITES[station]
    meta = json.loads((folder/(station+".json")).read_bytes())["stations"][0]
    sensor = next(k for k in meta["bins"]["bins"] if k["num"]==b)
    for file in sorted(folder.glob(station+"_*.json")):
        raw = file.read_bytes()
        files[file.name] = hashlib.sha256(raw).hexdigest()
        for r in json.loads(raw)["data"]:
            t = int(datetime.strptime(r["t"],"%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp())
            try:
                speed, angle = float(r["s"]), float(r["d"])
                if int(r["b"]) != b or not 0 <= angle <= 360 or not 0 <= speed < np.inf:
                    continue
            except (ValueError,TypeError):
                continue
            uv = speed * np.array([np.sin(np.radians(angle)),np.cos(np.radians(angle))])
            if t in data and np.any(uv != data[t]):
                raise ValueError("conflicting meter readings")
            data[t] = uv
    return data, dict(lat=meta["lat"],lon=meta["lng"],bin=b,distance_m=sensor["distance"],
                      depth_m=sensor["depth"],sources=files)


def score(pred,obs,k):
    err = (pred-obs)[k]
    e2 = (err*err).sum(1)
    bias = err.mean(0)
    return dict(vector_rmse=float(np.sqrt(e2.mean())), bias=bias.tolist(),
                mean_magn_error=float(np.sqrt(e2).mean()),
                centered_vector_rmse=float(np.sqrt(((err-bias)**2).sum(1).mean())))


def compare(folder):
    out = {}
    with np.load(folder/"recovery.npz") as a:
        times = a["grid"]
        for station in SITES:
            data, report = observations(folder,station)
            archive = a["base_"+station]
            field = {n:archive+a[n+"_"+station] for n in ("legacy","restored","scaled","trace","full")}
            field["raw"] = archive
            # Default six-minute records straddle the model time. The ±30-minute
            # variants estimate exposure to tidal phase mismatch only.
            for secs in (0,-1800,1800):
                rows = np.full_like(archive,np.nan,dtype=float)
                for i,t in enumerate(times+secs):
                    if t in data:
                        rows[i] = data[t]
                    elif t-180 in data and t+180 in data:
                        rows[i] = (data[t-180]+data[t+180])*.5
                valid = np.isfinite(rows).all(1)
                masks = {"all":valid}
                if secs == 0:
                    early = np.arange(len(times))<len(times)//2
                    masks.update(first=valid & early, second=valid & ~early)
                for panel,k in masks.items():
                    if k.sum():
                        report[f"{panel}_{secs}s"] = dict(n=int(k.sum()),
                            **{name:score(vec,rows,k) for name,vec in field.items()})
            out[station] = report
    return out


if __name__ == "__main__":
    folder,dest = map(Path,sys.argv[1:3])
    with dest.open("x") as fp:
        json.dump(compare(folder),fp,indent=2,allow_nan=False)
        fp.write("\n")
