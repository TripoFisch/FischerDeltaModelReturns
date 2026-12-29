"""Prepare and test two candidate cutoff fixes in private temporary package copies."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from difflib import unified_diff
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from fdmr_plugins.river_routing import fields
from fdmr_runner import publish
from fdmr_store import ChannelMeasurement, Store

from sv_cutoff import observations
from sv_measure import STARTS
from sv_routes import routes
from sv_sources import HERE, ROOT, save

PUB = "python/fdmr_runner/publish.py"
FIELD = "python/fdmr_plugins/river_routing/fields.py"
TESTS = ("python/tests/test_publish_cycle.py", "python/tests/test_hindcast_forecast.py")
OLD = "    return _fields.fit_shapes(gauges, chainage, lambda site: store.channel_measurements(SOURCE, site), method)"
WRAPPER = """    def measurements(site):
        rows = store.channel_measurements(SOURCE, site)
        # A hindcast may use a later revision of a prior survey, never a later visit.
        return rows if as_of is None else [m for m in rows if m.t <= as_of]

    return _fields.fit_shapes(gauges, chainage, measurements, method, now=as_of)"""


def revised(text, old, value):
    assert text.count(old) == 1, old
    return text.replace(old, value)


def variant(which):
    if which == "stock":
        return {}
    source = (ROOT / PUB).read_text()
    source = revised(
        source,
        "def fit_shapes(gauges, chainage, store: Store, method: str = POWER_LAW) -> dict:",
        "def fit_shapes(gauges, chainage, store: Store, method: str = POWER_LAW, *, as_of: int | None = None) -> dict:",
    )
    source = revised(
        source, OLD, WRAPPER if which == "wrapper" else OLD[:-1] + ", now=as_of)"
    )
    source = revised(
        source,
        "    shapes = fit_shapes(gauges, chainage, store, channel_method(region, reach))",
        "    shapes = fit_shapes(gauges, chainage, store, channel_method(region, reach),\n                        as_of=now if hindcast else None)",
    )
    fixture = {PUB: source}
    if which == "fields":
        origin = (ROOT / FIELD).read_text()
        fixture[FIELD] = revised(
            origin,
            "        ms = measurements(g.place_site)",
            "        ms = measurements(g.place_site)\n        if now is not None:\n            ms = [m for m in ms if m.t <= now]",
        )
    return fixture


def emit(which, folder):
    candidate = variant(which)
    delta = []
    names = set()
    for rel, new in candidate.items():
        package = Path(*Path(rel).parts[:2])
        if package not in names:
            shutil.copytree(
                ROOT / package,
                folder / package,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
            names.add(package)
        original = (folder / rel).read_text()
        (folder / rel).write_text(new)
        delta.extend(
            unified_diff(
                original.splitlines(True),
                new.splitlines(True),
                "a/" + rel,
                "b/" + rel,
                n=0,
            )
        )
    if delta:
        (HERE / ("cutoff-" + which + ".patch.txt")).write_text("".join(delta))
    (folder / "python").mkdir(exist_ok=True)
    for package in sorted((ROOT / "python").glob("fdmr_*")):
        if package.is_dir() and not (folder / "python" / package.name).exists():
            shutil.copytree(
                package,
                folder / "python" / package.name,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
    shutil.copyfile(ROOT / "python/pyproject.toml", folder / "python/pyproject.toml")


def cases(which):
    # The outer process never imports modified code. This child must use
    # the freshly copied package, not the checked-in tree.
    assert Path(publish.__file__).resolve() != ROOT / PUB
    assert Path(fields.__file__).resolve() != ROOT / FIELD
    from importlib import metadata

    assert metadata.version("fdmr") == "2.1.3"
    cut = STARTS[2023]
    old = cut - 10 * 365 * 86400
    gs, c, method = routes()["river"]
    g = gs[0]

    def rated(rows, chain=(g,), method=method, clock=None, as_of=cut):
        db = Store()
        try:
            for name, series in rows.items():
                db.put_channel_measurements("usgs", name, series)
            timer = SimpleNamespace(time=lambda: clock or cut)
            with patch.object(fields, "time", timer):
                try:
                    actual = publish.fit_shapes(chain, c, db, method, as_of=as_of)
                except ValueError:
                    return None
                expected = fields.fit_shapes(
                    chain,
                    c,
                    lambda key: [
                        v for v in rows.get(key, ()) if as_of is None or v.t <= as_of
                    ],
                    method,
                    now=as_of,
                )
            assert expected == actual
            return [s.area(10.0) for s in actual.values()]
        finally:
            db.close()

    earlier = observations(STARTS[2021], 1.0)
    later = observations(STARTS[2024], 2.0)
    item = ChannelMeasurement(cut, 10.0, 20.0, 5.0, 0.5)
    early = rated({g.site: earlier})
    blocked = rated({g.site: earlier + later}, clock=cut + 10**9)
    other = rated({g.site: earlier + later}, clock=cut - 10**8)
    exact = rated({g.site: [*earlier, item]})
    after = rated(
        {g.site: [*earlier, ChannelMeasurement(cut + 1, 10.0, 20.0, 5.0, 0.5)]}
    )
    assert early == blocked == other == after and early != exact
    earliest = observations(old, 1.0)[:8]
    assert rated({g.site: earliest}) is not None
    older = [
        ChannelMeasurement(m.t - 1, m.flow, m.area, m.width, m.velocity)
        for m in earliest
    ]
    assert rated({g.site: older}) is None
    assert rated({g.site: later}) is None
    feather, _, method = routes()["feather"]
    # Same-place station may use historical fits when recent data are insufficient.
    gridley = next(z for z in feather if z.site == "GRL")
    old_rows = observations(old - 500 * 86400, 1.0)
    fallback = rated({gridley.place_site: old_rows + later}, (gridley,))
    assert (
        fallback is not None and rated({gridley.place_site: later}, (gridley,)) is None
    )
    duplicate = rated({g.site: earlier, gs[1].site: later}, tuple(gs[:2]))
    assert duplicate == [early[0], early[0]]
    uniform, _, u = routes()["putah"]
    assert rated({}, tuple(uniform), u) == rated({}, tuple(uniform), u, as_of=None)
    live = rated({g.site: earlier + later}, as_of=None)
    assert live != blocked
    return {
        "historical_area": blocked[0],
        "included_exact_cutoff_area": exact[0],
        "unfiltered_live_area": live[0],
        "old_substitute_area": fallback[0],
        "checks": [
            "later visits",
            "wall clock",
            "at cutoff",
            "at lower bound",
            "below lower bound",
            "future only",
            "older same-place fallback",
            "neighbor fallback",
            "wide channel",
            "unchanged default",
        ],
    }


def run(which):
    with TemporaryDirectory(prefix="survey-package-") as tmp:
        dest = Path(tmp)
        emit(which, dest)
        env = os.environ.copy()
        build = [
            sys.executable,
            "-B",
            "-m",
            "pip",
            "--isolated",
            "install",
            "--disable-pip-version-check",
            "--target",
            str(dest / "installed"),
            "--no-index",
            "--no-deps",
            "--no-cache-dir",
            "--no-build-isolation",
            "--no-compile",
            "--quiet",
            str(dest / "python"),
        ]
        subprocess.run(build, env=env, check=True)
        env["PYTHONPATH"] = str(dest / "installed") + os.pathsep + env["PYTHONPATH"]
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        cmd = [sys.executable, "-B", str(HERE / "sv_patch.py"), "case", which]
        result = (
            {}
            if which == "stock"
            else json.loads(subprocess.check_output(cmd, env=env))
        )
        args = [
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "--import-mode=importlib",
            "-q",
            "-p",
            "no:cacheprovider",
            *[str(ROOT / t) for t in TESTS],
        ]
        p = subprocess.run(args, env=env, capture_output=True, text=True, check=False)
        if p.returncode != 0:
            print(p.stdout[-1600:], p.stderr[-240:])
            raise RuntimeError("Synthetic publisher tests did not pass")
        result["regressions"] = int(re.findall(r"(\d+) passed", p.stdout)[-1])
        return result


if __name__ == "__main__":
    if sys.argv[1:2] == ["case"]:
        print(json.dumps(cases(sys.argv[2])))
    else:
        row = {k: run(k) for k in ("stock", "wrapper", "fields")}
        assert row["wrapper"] == row["fields"]
        print(row["wrapper"])
        save("guarded-clock", row)
