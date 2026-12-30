"""Pin the entire study and regenerate exact receipts from preserved offline inputs."""

from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

directory = Path(__file__).resolve().parent
earlier = [
    directory.parent / name
    for name in (
        "hope216_channels_20261230",
        "hope216_moderate_20261230",
        "hope216_margin_20261230",
        "hope216_step_20261230",
    )
]
procedures = [
    "fixedline",
    "airsearch",
    "farmgrid",
    "orthostep",
    "edge_routes",
    "atlas",
    "radartimes",
    "polar",
    "pathsupport",
    "junctions",
    "gapcolors",
    "field_targets",
    "rice_budget",
    "fieldcontrast",
    "pans",
    "progress",
    "waterdays",
    "field_model",
    "field_scores",
    "spatialpolicy",
    "field_lock",
    "field_images",
    "field_transfer",
    "scene_pairs",
    "gate_memory",
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    result = {}
    for group, extension in [
        ("results", ".json"),
        ("scripts", ".py"),
        ("plans", ".md"),
    ]:
        result[group] = {
            p.name: sha(p)
            for p in sorted(directory.iterdir())
            if p.suffix == extension and p.name not in ("README.md", "checks.json")
        }
    result["source"] = {prior.name: sha(prior / "checks.json") for prior in earlier}
    assert len(result["results"]) == len(procedures) + 1
    return result


if __name__ == "__main__":
    assert __debug__ and len(sys.argv) == 6 and "fetch" not in sys.argv
    pinned = inventory()
    checks = directory / "checks.json"
    if checks.is_file():
        assert json.loads(checks.read_text()) == pinned
    for prior in earlier:
        source = json.loads((prior / "checks.json").read_text())
        for group in ("results", "plans", "scripts"):
            for name, digest in source[group].items():
                assert sha(prior / name) == digest
    for method in procedures:
        name, *args = method.split()
        subprocess.run(
            [sys.executable, "-B", directory / (name + ".py"), *sys.argv[1:], *args],
            check=True,
            stdout=subprocess.DEVNULL,
            env=dict(
                os.environ,
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="1",
                PROJ_NETWORK="OFF",
            ),
            timeout=190,
        )
        print("verified", method, flush=True)
    assert pinned == inventory()
    if not checks.is_file():
        with checks.open("x") as f:
            json.dump(pinned, f, indent=2, sort_keys=True)
            f.write("\n")
    print("Earlier evidence, plans and all frozen results verified")
