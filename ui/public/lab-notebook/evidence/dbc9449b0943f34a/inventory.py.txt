"""Look up file inventory without executing old extraction scripts."""
import csv
import io
import json
from pathlib import Path
import zipfile

from sensors import HERE, sha

ROOT = HERE.parents[3]
FILES = ["amber25/water.zip","amber30/sutter-ends.zip","amber31/water.zip"] + [
    "model/tools/validation/scorecard_20261225/"+x+"/water-trials.zip"
    for x in ("thirtieth","thirtyfirst")]


def identify(p):
    records = {}
    with zipfile.ZipFile(p) as z:
        for name in z.namelist():
            if name.endswith(".npz"):
                with zipfile.ZipFile(io.BytesIO(z.read(name))) as other:
                    records[name] = sorted(other.namelist())
            elif name.endswith(".csv"):
                rows = csv.DictReader(io.TextIOWrapper(z.open(name)))
                records[name] = sorted({(r["site"],r["field"],r["channel"]) for r in rows
                                       if r["site"] in ("SUT","SSS")})
            else:
                records[name] = None
    return dict(sha256=sha(p),fields=records)


def inspect_archives():
    return {k:identify(ROOT/k) for k in FILES}


if __name__=="__main__":
    print(json.dumps(inspect_archives(),indent=2))
