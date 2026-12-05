"""Acquire a frozen public Sutter catalogue in a separate research cache.

Credentials are read only by the normal adapter on the runner, never serialized.
No wet areas, stages or budget outcomes select which granules are downloaded.
"""

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
from fdmr_adapters import http, opera


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def main(args):
    here = Path(__file__).resolve().parent
    plan_path = here / "satellite-plan.json"
    plan = json.loads(plan_path.read_text())
    freeze = json.loads((here / "satellite-freeze.json").read_text())
    if hashlib.sha256(plan_path.read_bytes()).hexdigest() != freeze["plan_sha256"]:
        raise ValueError("Frozen satellite plan changed")
    maximum_tiles = plan["maximum_tiles"]
    amendment_sha = None
    if args.resource_amendment:
        amendment = json.loads(args.resource_amendment.read_text())
        if amendment["original_plan_sha256"] != freeze["plan_sha256"]:
            raise ValueError("Resource amendment is for another plan")
        maximum_tiles = amendment["maximum_tiles"]
        if maximum_tiles > 96 or maximum_tiles < plan["maximum_tiles"]:
            raise ValueError("Resource amendment exceeds the bounded acquisition")
        amendment_sha = hashlib.sha256(args.resource_amendment.read_bytes()).hexdigest()
    args.output.mkdir(parents=True, exist_ok=False)
    windows = [
        (
            int(datetime.fromisoformat(a).timestamp()),
            int(datetime.fromisoformat(b).timestamp()),
        )
        for a, b in plan["windows_utc"]
    ]
    rows = []
    for start, stop in windows:
        rows.extend(opera.search(opera.S1, tuple(plan["box"]), start, stop))
    rows = sorted({g["id"]: g for g in rows}.values(), key=lambda g: (g["t"], g["id"]))
    catalogue = {
        "retrieved_utc": datetime.now(UTC).isoformat(),
        "plan_sha256": freeze["plan_sha256"],
        "granules": rows,
        "count": len(rows),
        "selection": "All catalogue granules; no imagery-dependent selection",
        "resource_amendment_sha256": amendment_sha,
    }
    save(args.output / "catalogue.json", catalogue)
    if not rows or len(rows) > maximum_tiles:
        save(
            args.output / "receipt.json",
            {
                "status": "no_public_granules"
                if not rows
                else "bounded_tile_limit_exceeded",
                "count": len(rows),
                "no_zero_water_inference": True,
            },
        )
        print(json.dumps({"count": len(rows), "downloaded": 0}), flush=True)
        return
    # Keep the catalogue immutable across retries; normal adapter handles auth,
    # byte hashes, original WTR classes and atomic versioned cache replacement.
    opera.search = lambda short_name, box, start, end, client=None: [
        g for g in rows if start <= g["t"] <= end
    ]
    adapter = opera.OperaAdapter(args.cache)
    errors = []
    for attempt in range(plan["maximum_attempts"]):
        try:
            kept = adapter.fetch(tuple(plan["box"]), windows, per_run=maximum_tiles)
            if not kept:
                break
        except http.PartialFetch as exc:
            # HTTP failures contain product URLs, not the local token.
            errors.append(
                {
                    "attempt": attempt + 1,
                    "error_type": type(exc).__name__,
                    "kept": exc.kept,
                }
            )
    tiles = []
    for tile_id, z in adapter.tiles.items():
        if not opera.current_tile(z):
            continue
        path = args.cache / (tile_id + ".npz")
        tiles.append(
            {
                "id": tile_id,
                "path": str(path),
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "source_sha256": str(z["source_sha256"]),
                "t": int(z["t"]),
            }
        )
    complete = {t["id"] for t in tiles} == {g["id"] for g in rows}
    save(
        args.output / "receipt.json",
        {
            "status": "complete" if complete else "incomplete_downloads",
            "tiles": tiles,
            "failures": errors,
            "class_schema": opera.CLASSIFICATION_VERSION,
            "no_storage_or_dry_truth_inferred": True,
        },
    )
    print(
        json.dumps({"catalogue": len(rows), "tiles": len(tiles), "complete": complete}),
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--resource-amendment", type=Path)
    main(parser.parse_args())
