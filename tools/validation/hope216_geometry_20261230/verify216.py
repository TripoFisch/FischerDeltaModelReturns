"""Recompute every local study, asserting exact receipt and source matches."""

from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import json
import platform
import os
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVENT = HERE.parent / "new_hope_events_20261230"
TASKS = {
    "compare": "survey",
    "segment": "western",
    "points": "points",
    "observe216": "shoreline",
    "district": "district",
    "margin": "gap",
    "storage216": None,
    "boundary216": "conservative",
    "transfer216": "future",
    "balance216": "balanced",
    "optics216": "flags",
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def earlier():
    path = EVENT / "verification.json"
    for group in ("results", "scripts"):
        for name, expected in read(path)[group].items():
            assert digest(EVENT / name) == expected
    return digest(path)


def check():
    if sys.flags.optimize or len(sys.argv) != 3:
        raise ValueError(
            "Use verify216.py SURVEY_CACHE EVENT_CACHE with assertions enabled"
        )
    data, event = (Path(item).resolve() for item in sys.argv[1:])
    assert all(p.is_dir() and not p.is_relative_to(ROOT) for p in (data, event))
    hold = earlier()
    outputs = {}
    for key, name in TASKS.items():
        if name:
            file = HERE / (name + ".json")
            outputs[file.name] = digest(file)
        print("Replaying", key, flush=True)
        subprocess.run(
            [sys.executable, "-B", str(HERE / (key + ".py")), str(data), str(event)],
            cwd=ROOT,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
            check=True,
            stdout=subprocess.DEVNULL,
        )
        if name:
            assert outputs[file.name] == digest(file)
    assert hold == earlier()
    physics = read(HERE / "conservative.json")
    assert physics["decision_gate"]["mapped"]["passes"]
    assert not physics["decision_gate"]["unrestricted"]["passes"]
    assert physics["lines"]["canal_sha256"] == digest(
        event.parent / "partition" / "new-hope-lines.geojson"
    )
    assert physics["lines"]["checked_drains"] == 98
    assert physics["checks"]["cycles"] == 162
    q = read(HERE / "balanced.json")
    for mode, dates in q["scores"].items():
        for day, r in dates.items():
            for support in ("symmetric", "vote"):
                current = r["mapped"][support]
                previous = r["base"][support]
                assert current["total"]["n"] == previous["total"]["n"]
                assert (
                    current["total"]["wrong"]
                    == current["core"]["wrong"] + current["fringe"]["wrong"]
                )
                if "-04-" in day:
                    assert current["total"]["wrong"] < previous["total"]["wrong"]
                    assert current["total"]["square"] < previous["total"]["square"]
                    assert (current["core"]["wrong"] > previous["core"]["wrong"]) == (
                        mode == "volume"
                    )
                else:
                    assert day == "1986-05-08" and current == previous
    alternate = read(HERE / "flags.json")
    assert alternate["forecast_sha256"] == digest(HERE / "balanced.json")
    assert len(alternate["days"]) == 2
    for day in alternate["days"].values():
        for rate in day.values():
            for variant in rate.values():
                one = variant["total"]
                assert 0 <= one["disputed_change"] <= one["changed"]
                for branch in one.values():
                    if isinstance(branch, dict):
                        assert branch["base"] > branch["mapped"]
    worst = max(
        m["error_m3"]
        for s in q["steps"]
        for m in s["models"].values()
        if "error_m3" in m
    )
    assert worst < 1.0e-4
    return dict(
        python=platform.python_version(),
        libraries={
            name: version(name)
            for name in [
                "numpy",
                "scipy",
                "rasterio",
                "pyproj",
                "shapely",
                "pyshp",
                "pypdf",
            ]
        },
        event_receipt=hold,
        scripts={p.name: digest(p) for p in sorted(HERE.glob("*.py"))},
        plans={
            p.name: digest(p)
            for p in sorted(HERE.glob("*.md"))
            if p.name != "README.md"
        },
        results=outputs,
        passes=list(TASKS),
        mass_residual_m3=worst,
    )


if __name__ == "__main__":
    result = check()
    text = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    path = HERE / "checks.json"
    if path.is_file():
        assert text == path.read_text()
    else:
        with path.open("x") as f:
            f.write(text)
    print("All studies replayed. Earlier inputs unchanged.")
