"""Add opt-in cubic companion and batch query only to an archived audit harness."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("harness", type=Path)
    args = parser.parse_args()
    path = args.harness / "src/main.rs"
    original = path.read_text()
    source = original
    old = '        for p in arr(&m["days"]) { engine.load_day(&bytes(p)).unwrap(); }'
    addition = '\n        for p in arr(&m["views"]) { engine.load_views(&bytes(p)).unwrap(); }\n        for p in arr(&m["cubic"]) { engine.load_cubic_transport(&bytes(p)).unwrap(); }'
    if source.count(old) != 1 or '"research_cubic_sampler"' in source:
        raise ValueError("Fresh expected archived harness required")
    source = source.replace(old, old + addition)
    old = '"internal_max_dt_s":fdmr_compute::MAX_DT,'
    if source.count(old) != 1:
        raise ValueError("Runtime identity must already exist")
    source = source.replace(old, old + '"research_cubic_sampler":true,')
    path.write_text(source)
    query = Path(__file__).with_name("query.rs").read_bytes()
    (args.harness / "src/p3_query.rs").write_bytes(query)
    with (args.harness / "Cargo.toml").open("a") as stream:
        stream.write('\n[[bin]]\nname = "p3-native-query"\npath = "src/p3_query.rs"\n')
    (args.harness / "cubic-harness-receipt.json").write_text(
        json.dumps(
            {
                "research_only": True,
                "before_sha256": hashlib.sha256(original.encode()).hexdigest(),
                "after_sha256": hashlib.sha256(source.encode()).hexdigest(),
                "query_sha256": hashlib.sha256(query).hexdigest(),
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
