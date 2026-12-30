"""Pin the published coordinates. No forecast record or observation is read."""

import argparse
import hashlib
import json
import pathlib
import urllib.request
from concurrent.futures import ThreadPoolExecutor

folder = pathlib.Path(__file__).parent
root = folder.parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("cache", type=pathlib.Path)
args = parser.parse_args()


def pin(f):
    name = f.parent.name
    bay = name == "sf-bay-delta"
    outdir = args.cache / name
    outdir.mkdir(exist_ok=True, parents=True)
    base = (
        "https://tripofisch.com/sturgeon/"
        + ("bay-delta" if bay else name)
        + "/data/"
        + name
        + "/current/"
        + ("versions/ours/" if bay else "")
    )
    inp = json.loads(f.read_bytes())
    out = {
        "map_sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
        "base": base,
        "geometry": {},
    }
    if bay and "marsh_water" in inp["provenance"]:
        patch = json.loads(
            (
                folder
                / (
                    "hull-results.json"
                    if "projection" in inp["provenance"]["marsh_water"]
                    else "marsh-results.json"
                )
            ).read_bytes()
        )
        assert patch["candidate_map_sha256"] == out["map_sha256"]
        del inp["provenance"]["marsh_water"]
        inp["geojson"]["features"] = [
            f
            for f in inp["geojson"]["features"]
            if (f.get("properties") or {}).get("study") != "marsh-water-20261230"
        ]
        out["map_sha256"] = hashlib.sha256(
            json.dumps(inp, separators=(",", ":")).encode()
        ).hexdigest()
    for reach in inp["reaches"]:
        path = outdir / (reach + ".json")
        if not path.exists():
            with urllib.request.urlopen(
                urllib.request.Request(
                    base + "geometry/" + path.name,
                    headers={
                        "User-Agent": "Sturgeon-local-geometry-review",
                        "Accept": "application/json",
                    },
                ),
                timeout=30,
            ) as r:
                raw = r.read(32000000)
                assert r.status == 200
                d = json.loads(raw)
                assert "lines" in d or "triangles" in d
                path.write_bytes(raw)
        out["geometry"][reach] = hashlib.sha256(path.read_bytes()).hexdigest()
    return name, out


with ThreadPoolExecutor(3) as pool:
    results = dict(
        pool.map(pin, sorted((root / "regions").glob("*/display_water.json")))
    )
path = folder / "inputs.json"
if path.exists():
    assert results == json.loads(path.read_bytes()), "Map or geometry changed"
else:
    path.write_text(json.dumps(results, indent=2) + "\n")
