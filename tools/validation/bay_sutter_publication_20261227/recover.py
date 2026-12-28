"""Strictly numeric read of a historical publication, with no runner dependencies."""
import io
import json
from pathlib import Path
import zipfile
import numpy as np
import hashlib
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent/"bay_sutter_levels_20261227/december.json"
CHANNELS = [379,383]
KEY = "amber30/sutter-ends.zip"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def convert(root):
    path = root / KEY
    digest = json.loads(ARCHIVE.read_bytes())[KEY]["sha256"]
    assert sha(path)==digest
    low = int(datetime(2026,12,15,tzinfo=timezone.utc).timestamp())
    high = low + 11*86400
    data = {}
    with zipfile.ZipFile(path) as archive:
        for branch in ("own","ref"):
            geom = json.loads(archive.read(branch+".json"))
            with np.load(io.BytesIO(archive.read(branch+".npz")),allow_pickle=False) as f:
                clock = f["t"]
                assert clock.min()>=low and clock.max()<high and np.all(clock%900==0) and np.all(np.diff(clock)==900)
                data[branch+"_time"] = clock.astype("int64")
                index = [list(f["ids"]).index(c) for c in CHANNELS]
                assert [geom["elements"][j]["id"] for j in index] == CHANNELS
                for key in ("level","area","flow_up","flow_down"):
                    v = f[key][:,index]
                    assert v.shape==(len(clock),2) and np.isfinite(v).all()
                    assert key!="area" or (v>0).all()
                    data[branch+"_"+key] = v
    p = Path("sloughs.npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    np.savez_compressed(p,**data)
    record = dict(columns=CHANNELS,source=digest,sha256=sha(p),reader=sha(Path(__file__)))
    p.with_suffix(".json").write_text(json.dumps(record,indent=2)+"\n")


if __name__=="__main__":
    import sys
    convert(Path(sys.argv[1]))
