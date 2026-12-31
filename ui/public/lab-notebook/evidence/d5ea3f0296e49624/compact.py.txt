"""Keep the public tables concise by checking and skipping already reported score rows."""
import csv
import json
from pathlib import Path
import sys

from issued import sha


def data(path):
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    def key(r):
        return tuple(r[z] for z in ("pair","panel","dates","horizon","model"))
    by_id = {key(r):r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError("Repeated score")
    return by_id


def compact(earlier, later, out):
    a = data(earlier/"scores.csv")
    b = data(later/"scores.csv")
    if any(b.get(k)!=v for k,v in a.items()):
        raise ValueError("Earlier result differs")
    if len(a)>=len(b):
        raise ValueError("No new models")
    original = json.loads((earlier/"verification.json").read_bytes())
    current = json.loads((later/"verification.json").read_bytes())
    if any(original[k] != current[k] for k in ("audit","observationsSHA256","clocks")):
        raise ValueError("Different evaluation sample")
    out.mkdir(mode=0o700)
    fields = list(next(iter(b.values())))
    with (out/"additional.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(row for k,row in b.items() if k not in a)
    current.update(reused=len(a), added=len(b)-len(a), fullSHA256=sha(later/"scores.csv"),
                   earlierSHA256=sha(earlier/"scores.csv"))
    with (out/"comparison.json").open("x") as f:
        json.dump(current,f,indent=2)
        f.write("\n")


if __name__ == "__main__":
    compact(*(Path(p) for p in sys.argv[1:]))
