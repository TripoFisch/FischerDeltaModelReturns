"""Build a study-only fit and a reviewable patch. Never alter the original module."""

from __future__ import annotations

import ast
import difflib
import hashlib
import inspect
from functools import lru_cache
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement

from flume_geometry import shape
from flume_guarded_fit import fit as guarded
from flume_measurements import PRIMARY, measures
from flume_scores import current, partition
from flume_sources import HERE, save

EXPECTED = "37f7c8212a71cdb2e1adb6742ee51c0c9d31ae9093e30cf51bc4792ba97d5cdb"
FILE = "python/fdmr_plugins/river_routing/channel.py"
PLACE = "    def r2(c: np.ndarray, y: np.ndarray) -> float:\n"
ADDITION = """        # A rectangular section can have identical widths at every flow.
        # R-squared is undefined for constant targets. Report a finite fit
        # diagnostic without changing either exponent or hinge selection.
        if np.ptp(y) == 0:
            tol = 64 * np.finfo(float).eps * max(1.0, abs(float(y[0])))
            return float(np.max(np.abs(d @ c - y)) <= tol)
"""


@lru_cache
def candidate():
    # Work only with the trusted, pinned project function. No downloaded
    # text, experiment inputs or arbitrary filenames enter this function.
    path = Path(channel.__file__)
    base = path.read_text(encoding="utf-8")
    assert hashlib.sha256(base.encode()).hexdigest() == EXPECTED
    src = inspect.getsource(channel.fit)
    assert base.count(src) == 1 and src.count(PLACE) == 1
    modified = src.replace(PLACE, PLACE + ADDITION)
    assert base.count(PLACE) == 1
    updated = base.replace(src, modified)
    patch = "".join(
        difflib.unified_diff(
            base.splitlines(True),
            updated.splitlines(True),
            fromfile="a/" + FILE,
            tofile="b/" + FILE,
            n=1,
        )
    )
    if (HERE / "constant-width.patch.txt").exists():
        assert (HERE / "constant-width.patch.txt").read_text() == patch
    else:
        (HERE / "constant-width.patch.txt").write_text(patch)
    # Check the reviewed, ordinary Python candidate against the patched
    # production function. This does not interpret generated source.
    assert ast.dump(ast.parse(modified)) == ast.dump(
        ast.parse(inspect.getsource(guarded))
    )
    return guarded


def records(q, a, w):
    return [
        ChannelMeasurement(i, float(x), float(y), float(z), float(x / y))
        for i, (x, y, z) in enumerate(zip(q, a, w, strict=True))
    ]


def audit(ms, since=None):
    result = {}
    try:
        stock = channel.fit(ms, since=since)
    except ZeroDivisionError as exc:
        assert "division by zero" in str(exc)
        result["stock"] = "ZeroDivisionError"
        stock = None
    else:
        result["stock"] = (
            "unavailable"
            if stock is None
            else "hinged"
            if stock.q_break > 0
            else "single"
        )
    changed = candidate()(ms, since=since)
    result["guarded"] = (
        "unavailable"
        if changed is None
        else "hinged"
        if changed.q_break > 0
        else "single"
    )
    if changed is None:
        assert stock is None and result["stock"] == "unavailable"
        return result
    result["diagnostics"] = [changed.area_r2, changed.width_r2]
    assert np.isfinite(list(vars(changed).values())).all()
    q = np.array([item.flow for item in ms if item.flow > 0])
    if stock is not None:
        assert np.array_equal(stock.area(q), changed.area(q))
        assert np.array_equal(stock.width(q), changed.width(q))
        assert np.array_equal(stock.velocity(q), changed.velocity(q))
        assert all(
            x == getattr(stock, k)
            for k, x in vars(changed).items()
            if not k.endswith("_r2")
        )
        result["diagnostic_changed"] = changed != stock
    return result


def on_survey(sec, z):
    q = z[:, 1]
    a, w = sec.wet(z[:, 0]).totals()
    ms = records(q, a, w)
    result = audit(ms)
    return result, candidate()(ms)


def synthetic():
    cases = {}
    controls = {}
    for name in PRIMARY:
        sec = shape(name)
        z = measures(name)
        for kind in ("high", "interior", "grouped"):
            fit, _ = partition(z, kind)
            case = name + "-" + kind
            y, safe = on_survey(sec, z[fit])
            stock, _ = current(sec, z[fit])
            assert np.array_equal(stock.area(z[:, 1]), safe.area(z[:, 1]))
            assert np.array_equal(stock.width(z[:, 1]), safe.width(z[:, 1]))
            assert np.array_equal(stock.velocity(z[:, 1]), safe.velocity(z[:, 1]))
            controls[case] = y
    q = np.geomspace(0.001, 3.0, 80)
    curved = q**0.5 * np.maximum(q / q[39], 1.0) ** 0.42
    for xscale in (0.001, 1.0, 1.0e3):
        for width in (1.0, 1.934, 2.0, 4.0, 10.0, 100.0):
            const = np.full_like(q, width)
            tests = {
                "fixed_width": (curved, const),
                "fixed_both": (const, const),
                "fixed_area": (const, curved),
                "near_width": (curved, const * (1.0 + 1.0e-12 * q)),
                "small": (curved[:7], const[:7]),
                "repeated": (curved[::4].repeat(4), const),
                "weak": (
                    q**0.5
                    * np.maximum(q / q[39], 1.0) ** 0.00001
                    * (1.0 + np.sin(q * 43.0) * 0.00001),
                    const,
                ),
            }
            for key, (a, w) in tests.items():
                x = q[: len(a)] if key != "repeated" else q[::4].repeat(4)
                case = f"{xscale}_{width}_{key}"
                checked = audit(records(x * xscale, a * xscale, w))
                if key == "small":
                    assert checked["guarded"] == "unavailable"
                cases[case] = checked
    flat = np.ones(20)
    cases["one_discharge"] = audit(records(flat, flat, flat))
    assert any(z["stock"] == "ZeroDivisionError" for z in cases.values())
    print(
        "synthetic",
        len(cases),
        "failures",
        sum(z["stock"] == "ZeroDivisionError" for z in cases.values()),
        "UK",
        len(controls),
    )
    save("guard", {"source": EXPECTED, "synthetic": cases, "uk": controls})


if __name__ == "__main__":
    synthetic()
