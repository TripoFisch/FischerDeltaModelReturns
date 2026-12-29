"""Lock the plan, training material, source code and all summer diagnostics."""

import re
import sys
from datetime import UTC, datetime

from gridley_sources import CACHE, DATES, HERE, ROOT, THERMAL, digest, read, save

FIXED = (
    "python/fdmr_adapters/cnrfc.py",
    "python/fdmr_runner/forecast.py",
    "python/fdmr_plugins/river_routing/channel.py",
    "python/fdmr_plugins/river_routing/model.py",
    "regions/sf-bay-delta/feather.json",
    "regions/sf-bay-delta/region.toml",
    "tools/validation/river_budget/inputs/tributary_measurements.json",
    "tools/validation/watershed_20261227/gridley.json",
    "tools/validation/watershed_20261227/receipts.json",
    "tools/validation/bay_clock_20261227/pulses.py",
)


def deps():
    files = [ROOT / name for name in FIXED] + [THERMAL / "receipts.json"]
    for key in (2021, 2022, 2023, 2024, 2026):
        files.extend([THERMAL / f"source-{key}.json", THERMAL / f"water-{key}.npz"])
    return {str(p.relative_to(ROOT)): digest(p) for p in files}


def locked():
    assert not (HERE / "before.json").exists()
    assert not list(CACHE.glob("winter-*"))
    assert not list(HERE.glob("*-winter.json"))
    public = {}
    for p in sorted(HERE.iterdir()):
        if p.name in ("__pycache__", ".ruff_cache"):
            continue
        assert (
            p.is_file() and p.suffix in (".py", ".md", ".json") and not p.is_symlink()
        )
        assert all(v.rstrip() == v for v in p.read_bytes().splitlines())
        public[p.name] = digest(p)
    archive = {
        p.name: digest(p)
        for p in sorted(CACHE.glob("*"))
        if p.suffix in (".bin", ".receipt")
    }
    assert read("choices")["managed_2023"] is None
    assert all(
        (HERE / f"products-{g}.json").is_file() for g in ("2023", "2024", "2026")
    )
    out = {
        "utc": datetime.now(UTC).isoformat(),
        "winter": DATES["winter"],
        "basis": "Prior summer studies and training are development evidence. Collect winter Gridley only after this lock.",
        "files": public,
        "summer_inputs": archive,
        "external": deps(),
        "selection": read("choices"),
        "lag_selection": read("lag-selection"),
        "primary": {
            "regime_switch": "change_2",
            "retained_loss": "offset24",
            "interval": "nearest twelve",
        },
    }
    save("before", out)


def check():
    data = read("before")
    for table, folder in (
        ("files", HERE),
        ("summer_inputs", CACHE),
        ("external", ROOT),
    ):
        for name, sha in data[table].items():
            assert (
                re.fullmatch(r"[0-9a-zA-Z_./-]+", name)
                and ".." not in name
                and not name.startswith("/")
            )
            p = folder / name
            assert not p.is_symlink() and digest(p) == sha, name
    assert list(DATES["winter"]) == data["winter"]
    return data


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        locked()
    elif sys.argv[1:] != ["check"]:
        raise ValueError("freeze or check")
    t = check()
    print(t["utc"], len(t["files"]), len(t["summer_inputs"]), len(t["external"]))
