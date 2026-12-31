"""Require identical scores and count releases only once per publication."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("report", type=Path)
    opt = p.parse_args()
    data = json.loads(opt.report.read_bytes())
    versions = data.pop("releaseByStart")
    starts = {s for r in data["regions"]["sf-bay-delta"] for s in r["startsUTC"]}
    baseline = (
        json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        + "\n"
    ).encode()
    digest = hashlib.sha256(baseline).hexdigest()
    assert digest == "c95855eee11a8c7520116fc102ae6be0684f93a2c5ed68669d2cbb7a467efe7e"
    assert starts == set(versions) and len(starts) == 24
    print(
        json.dumps(
            {
                "originalSHA256": digest,
                "reportedStarts": len(starts),
                "unidentified": len(starts - set(versions)),
                "versions": Counter(versions.values()),
                "releaseByStart": versions,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
