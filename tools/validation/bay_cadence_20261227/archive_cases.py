"""Check only the already published salinity operator trials named in the protocol."""
from pathlib import Path
import io
import json
import hashlib
import tarfile
import numpy as np

HERE=Path(__file__).resolve().parent
ARCH=HERE.parent/"salinity_operator"
CASES=("sep18","reserved_oct18","storm_nov17")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(case):
    assert case in CASES
    file=ARCH/("event-"+case+".tar.gz")
    proof=json.loads((ARCH/"evidence-manifest.json").read_bytes())["archives"][file.name]
    assert sha(file)==proof["sha256"]
    with tarfile.open(file) as t:
        def read_member(suffix):
            name="delta/"+case+suffix
            payload=t.extractfile(name).read()
            assert hashlib.sha256(payload).hexdigest()==proof["members"][name]["sha256"]
            return payload
        info=json.loads(read_member(".json"))
        raw=read_member(".npz")
        assert hashlib.sha256(raw).hexdigest()==info["trace_sha256"]
        with np.load(io.BytesIO(raw),allow_pickle=False) as d:
            data={k:d[k] for k in ["observed","times","station_names","persistence","free_legacy",
                                  "once_legacy_10km_legacy","free_given","once_legacy_10km_given"]}
    assert info["event"]["name"]==case and len(data["station_names"])==8
    return info,data,proof["sha256"]
