"""Verify every parsed forecast cell against the earlier private implementation."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path

from fdmr_adapters import cnrfc


def verify(folder, previous):
    spec = importlib.util.spec_from_file_location("fdmr_adapters.saved_cnrfc", previous)
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)
    files = series = count = 0
    h = hashlib.sha256()
    for item in sorted(folder.glob("*/*.zip")):
        data = item.read_bytes()
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            header = next(
                csv.reader(
                    io.StringIO(z.read(z.namelist()[0]).decode("utf-8", "replace"))
                )
            )
        issued, rows = cnrfc.parse(data, header)
        assert issued == item.stem and (issued, rows) == prior.parse(data, header)
        files += 1
        series += len(rows)
        for key, seq in sorted(rows.items()):
            count += len(seq)
            h.update(
                json.dumps(
                    [
                        item.parent.name,
                        issued,
                        key,
                        [(v.t, v.value, v.qualifier) for v in seq],
                    ],
                    allow_nan=False,
                    separators=(",", ":"),
                ).encode()
            )
    assert files == 353 and series > 0 and count > 0
    return {
        "archives": files,
        "point_issues": series,
        "unchanged_predictions": count,
        "values_digest": h.hexdigest(),
        "prior_source": hashlib.sha256(previous.read_bytes()).hexdigest(),
        "new_source": hashlib.sha256(Path(cnrfc.__file__).read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "previous", "output"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    summary = verify(a.archive, a.previous)
    print(summary)
    with a.output.open("x") as f:
        f.write(json.dumps(summary, indent=2) + "\n")
