"""Clip only the already scored parts of two private desktop research archives."""
import csv
import datetime as dt
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def stamp(day):
    return dt.datetime(2026, 12, day, tzinfo=dt.UTC).timestamp()


def archive(path, key):
    with zipfile.ZipFile(path) as f:
        return np.load(io.BytesIO(f.read(key + ".npz")), allow_pickle=False)


def subset(a, lo, hi):
    x = (a["t"] >= stamp(lo)) & (a["t"] < stamp(hi+1))
    assert np.all(np.diff(a["t"][x]) == 900)
    return x


def extract(root):
    geo, water, fork = [root / n for n in (
        "amber24/extract.zip", "amber25/water.zip", "amber31/water.zip")]
    with zipfile.ZipFile(geo) as f:
        edges = json.loads(f.read("ours-elements.json"))
    with zipfile.ZipFile(water) as f:
        gauges = json.loads(f.read("gauges.json"))
    receipt = {
        "sha256": {p.parent.name + "/" + p.name: hashlib.file_digest(p.open("rb"), "sha256").hexdigest()
                   for p in [geo, water, fork, Path(__file__)]},
        "junction": [[x["id"], x["up"], x["down"]] for x in edges
                     if 398 in (x["up"], x["down"])],
    }
    assert sorted(receipt["junction"]) == [[488,397,398],[489,373,398],[490,398,399]]
    for key, lo, hi, start, end in (("dec02",5,14,5,10), ("dec20",20,25,15,25)):
        a = archive(water, key)
        x = subset(a, lo, hi)
        t = a["t"][x]
        data = dict(time=t)
        for j in (488,489,490):
            i = a["id"].tolist().index(j)
            for name, val in [
                ("in",a["q"][x,i,0]),("out",a["q"][x,i,1]),
                ("v",a["v"][x,i]),("ec",a["ec"][x,i]),
            ]:
                data[name+str(j)] = val
        for i, name in enumerate(a["labels"].tolist()):
            if name.endswith("_398"):
                data[name] = a["ext"][x,i]
                data["conc_"+name] = a["conc"][x,i]
        assert len(data) == 17
        for name in ("specific_conductance", "discharge"):
            rows = dict(gauges["381142122015801/"+name])
            data[name] = [rows.get(int(k),np.nan) for k in t]
        a = archive(fork,key)
        if len(a["t"]) != len(a["q"]):
            # Do not impute a missing time coordinate, even at the tail.
            receipt[key] = {"time_count": len(a["t"]), "flow_count": len(a["q"])}
            np.savez_compressed(HERE/(key+".npz"), **data)
            continue
        x = subset(a, start, end)
        data["fork_time"] = a["t"][x]
        network = {}
        for j in [379,383,*range(414,422)]:
            i = a["channel"].tolist().index(j)
            network[j] = [int(a[k][i]) for k in ("node1","node2")]
            data["q"+str(j)] = a["q"][x,i,:]
            data["v"+str(j)] = a["wm"][x,i]
        receipt[key] = network
        np.savez_compressed(HERE/(key+".npz"), **data)
    (HERE/"extract.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
