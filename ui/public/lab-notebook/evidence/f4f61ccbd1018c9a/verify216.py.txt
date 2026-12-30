"""Offline exact replay of the New Hope observation comparison, one process at a time."""

from pathlib import Path
import hashlib, json, subprocess, os, sys
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent
EARLIER = ROOT.parent / "hope216_geometry_20261230"
EVENT = ROOT.parent / "new_hope_events_20261230"

METHODS = {
    "rebank_inputs": "baseline",
    "rebank_distance": "distance",
    "shore_limit": "shore",
    "image_shift": "registration",
    "cell_owner": "owner",
    "area_receipt": "projection",
    "label_bounds": "labels",
    "camera_mean": "combined",
    "error_limits": "limits",
    "net_loss": "loss",
    "level_tolerance": "uncertainty",
}


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def manifest():
    previous = json.loads((EARLIER / "checks.json").read_bytes())
    for key in ("plans", "scripts", "results"):
        for p, v in previous[key].items():
            assert sha(EARLIER / p) == v
    assert sha(EVENT / "verification.json") == previous["event_receipt"]
    versions = {k: version(k) for k in previous["libraries"]}
    assert versions == previous["libraries"]
    info = dict(
        terrain=sha(EARLIER / "checks.json"),
        event=previous["event_receipt"],
        versions=versions,
    )
    for key, ext in [("plans", ".md"), ("results", ".json"), ("scripts", ".py")]:
        info[key] = {
            p.name: sha(p)
            for p in sorted(ROOT.glob("*" + ext))
            if p.name not in ("README.md", "checks.json")
        }
    assert {name + ".json" for name in METHODS.values()} == info["results"].keys()
    assert len(info["plans"]) == len(METHODS)
    return info


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Use python -B verify216.py SURVEY_CACHE EVENT_CACHE")
    inputs = [Path(k).resolve() for k in sys.argv[1:]]
    assert all(q.is_dir() and not q.is_relative_to(ROOT.parents[2]) for q in inputs)
    start = manifest()
    path = ROOT / "checks.json"
    if path.exists():
        assert start == json.loads(path.read_bytes())
    for method, receipt in METHODS.items():
        subprocess.run(
            [sys.executable, "-B", ROOT / (method + ".py"), *inputs],
            check=True,
            cwd=ROOT.parents[2],
            stdout=subprocess.DEVNULL,
            timeout=180,
            env=dict(
                os.environ,
                PROJ_NETWORK="OFF",
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="1",
                PYTHONDONTWRITEBYTECODE="1",
            ),
        )
        assert sha(ROOT / (receipt + ".json")) == start["results"][receipt + ".json"]
        print("verified", receipt, flush=True)
    assert start == manifest()
    if not path.exists():
        with path.open("x") as f:
            json.dump(start, f, indent=2, sort_keys=True)
            f.write("\n")
    print("All prior source pins, studies and receipts verified")
