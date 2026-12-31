"""Count archive eligibility without publishing forecasts or guessing availability."""

import argparse
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

from fdmr_adapters import cnrfc


def audit(root):
    counts = Counter()
    groups = Counter()
    digests = []
    for z in sorted(root.glob("*/*.zip")):
        data = z.read_bytes()
        groups[z.parent.name] += 1
        digests.append((str(z.relative_to(root)), hashlib.sha256(data).hexdigest()))
        try:
            issue, _ = cnrfc.parse(data, [])
            cnrfc.issue_time(issue)
        except (ValueError, IndexError, zipfile.BadZipFile, KeyError):
            counts["invalid"] += 1
            continue
        counts["matched" if issue == z.stem else "mismatched"] += 1
        counts["sidecars"] += int(z.with_suffix(".receipt.json").exists())
    if not digests:
        raise ValueError("empty archive")
    return {
        "files": len(digests),
        "groups": dict(groups),
        "checks": dict(counts),
        "inventory": hashlib.sha256(
            json.dumps(digests, separators=(",", ":")).encode()
        ).hexdigest(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("report", type=Path)
    a = p.parse_args()
    result = audit(a.archive)
    print(result)
    with a.report.open("x") as f:
        f.write(json.dumps(result, indent=2) + "\n")
