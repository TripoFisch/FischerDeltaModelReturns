"""Offline exact replay with registered source and result digests."""

from pathlib import Path
import os
import subprocess
import sys
from importlib.metadata import version
from sources216 import HERE, CACHE, read, digest, report

STUDIES = {
    "hydro": "stage",
    "reference": "reference",
    "images": "scenes",
    "pairs": "pairs",
    "geometry": "geometry",
    "banks": "transfer",
    "scatter": "radar",
    "widths": "widths",
    "activation": "activation",
    "curves": "curves",
    "comparison": "gauge",
    "history": "memory",
    "statelag": "statememory",
    "lag": "lag",
    "twoclocks": "temporal",
    "cloud": "cloud",
    "flight": "flight",
    "relay": "relay",
    "waterline": "waterline",
    "causeway": "crossing",
    "viaduct": "rail",
    "separation": "corridor",
}


def replay():
    assert __debug__ and len(sys.argv) == 3
    assert "fetch" not in sys.argv
    lab = Path(sys.argv[2])
    assert lab.is_dir() and not lab.resolve().is_relative_to(HERE.parents[2])
    outputs = {key + ".json" for key in STUDIES.values()}
    plans = {
        p.name: digest(p) for p in sorted(HERE.glob("*.md")) if p.name != "README.md"
    }
    assert len(plans) == 22 and outputs <= {f.name for f in HERE.glob("*.json")}
    scripts = {p.name: digest(p) for p in sorted(HERE.glob("*.py"))}
    results = {name: digest(HERE / name) for name in sorted(outputs)}
    previous = HERE.parent / "hope216_geometry_20261230"
    methods = read(previous / "checks.json")["scripts"]
    for name in ("storage216.py", "agencies.py"):
        assert digest(previous / name) == methods[name]
    data = dict(
        results=results,
        plans=plans,
        scripts=scripts,
        prior=digest(previous / "checks.json"),
        environment={
            k: version(k)
            for k in ("numpy", "scipy", "rasterio", "pyproj", "packaging", "shapely")
        },
        python=sys.version.split()[0],
    )
    index = HERE / "checks.json"
    if index.exists():
        assert read(index) == data
    threads = {
        key: "1"
        for key in (
            "OMP_NUM_THREADS",
            "OPENBLAS_NUM_THREADS",
            "RAYON_NUM_THREADS",
            "MKL_NUM_THREADS",
        )
    }
    env = dict(os.environ, **threads, PYTHONDONTWRITEBYTECODE="1", PROJ_NETWORK="OFF")
    for study, output in STUDIES.items():
        print("Replay", study, flush=True)
        arg = lab / "floodonset" if study == "hydro" else lab
        cmd = [sys.executable, "-B", HERE / (study + "216.py"), CACHE, arg]
        subprocess.run(cmd, check=True, env=env, stdout=subprocess.DEVNULL, timeout=180)
        path = HERE / (output + ".json")
        assert digest(path) == results[path.name]
    assert digest(previous / "checks.json") == data["prior"]
    for p in HERE.iterdir():
        assert p.suffix in (".py", ".json", ".md") and p.is_file()
        assert all(
            v not in p.read_bytes()
            for v in (b"/s" + b"rv/", b"/ho" + b"me/", b"?si" + b"g=", b"&si" + b"g=")
        )
    print(
        "Verified",
        len(STUDIES),
        "studies",
        len(plans),
        "plans",
        len(scripts),
        "scripts",
    )
    report(data, "checks")


if __name__ == "__main__":
    replay()
