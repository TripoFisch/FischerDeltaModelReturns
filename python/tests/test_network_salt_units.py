"""Regressions for concentration units, daily precision, and the frozen field trials."""

import json
from pathlib import Path

import numpy as np
import pytest

import fdmr_py
from fdmr_plugins import stratification
from fdmr_plugins.open_network.salt import fixed_chloride
from fdmr_runner.network_run import salinity_from_chloride

STUDY = Path(__file__).resolve().parents[2] / "tools/validation/network_salt_units_20261227"


def receipt(name):
    return json.loads((STUDY / (name + ".json")).read_bytes())


def test_unit_is_explicit_and_not_guessed_from_magnitude():
    for x in (0, 0.05, 17.6, 33.4, 38.5, 19374):
        assert fixed_chloride({"value": x}) == fixed_chloride({"chloride_mg_l": x}) == x
        assert salinity_from_chloride(fixed_chloride({"salinity_psu": x})) == pytest.approx(x, abs=1e-10)
    assert fixed_chloride({"source": "rws", "site": "tidal"}) is None


@pytest.mark.parametrize(
    "src",
    [
        {},
        {"source": "rws"},
        {"site": "tidal"},
        {"site": "", "source": "rws"},
        {"source": "rws", "site": "tidal", "units": "psu"},
        {"salinity_psu": 1, "chloride_mg_l": 1},
        {"salinity_psu": 2, "value": 2},
        {"value": 33, "unit": "psu"},
        {"salinity_psu": 3, "site": "tidal", "source": "rws"},
        {"chloride_mg_l": True},
        {"chloride_mg_l": -1},
        {"salinity_psu": float("inf")},
        {"value": float("nan")},
        {"value": "3.5"},
        {"salinity_psu": 1e307},
    ],
)
def test_bad_inputs_never_silently_choose_a_unit(src):
    with pytest.raises(ValueError):
        fixed_chloride(src)


def test_source_paths(monkeypatch):
    monkeypatch.syspath_prepend(str(STUDY))
    from salt_audit import probe

    sea, river, initial = probe({"salinity_psu": 33.4}, {"salinity_psu": 0.2})
    np.testing.assert_allclose(salinity_from_chloride(sea), 33.4, rtol=0, atol=1e-10)
    for arr in (river, initial):
        np.testing.assert_allclose(salinity_from_chloride(arr), 0.2, rtol=0, atol=1e-10)
    measured = {"source": "rws", "site": "fixture"}

    def series(source, site, quantity, t0, t1):
        assert (source, site, quantity) == ("rws", "fixture", "chloride")
        return [(0, 200.0), (300, 500.0)]

    sea, river, initial = probe(measured, measured, series)
    np.testing.assert_array_equal(sea, [200.0, 500.0])
    np.testing.assert_array_equal(river, sea)
    assert np.all(initial == 200.0)


@pytest.mark.parametrize("precise", [False, True])
def test_daily_precision_survives_vertical_diagnostic(tmp_path, precise):
    (tmp_path / "r").mkdir()
    path = tmp_path / "r" / "d.quality.fdf"
    values = [0.05, 2.27, 18.137, 38.5]
    fields = [("salinity", "psu", not precise, values), ("depth", "m", True, values)]
    fdmr_py.write_field_file(str(path), "r:quality", 1, 2, 1, 2, 0, 900, fields)
    original = fdmr_py.read_field_file(str(path))[-1]
    stratification.add_to_days(
        tmp_path, "r", ["d"], np.ones((2, 2)), np.array([0, 900]), salinity_f32=precise
    )
    result = fdmr_py.read_field_file(str(path))[-1]
    assert [s[0] for s in result] == ["salinity", "depth", "ri_e"]
    for before, after in zip(original, result):
        np.testing.assert_array_equal(before[2], after[2])
    if precise:
        np.testing.assert_array_equal(np.array(values, dtype=np.float32), result[0][2])


def test_archived_comparison_retains_compact_failures():
    sources = receipt("conversion")["regions"]
    explicit = {k for k, v in sources.items() if v["kind"] == "explicit"}
    assert len(sources) == 9 and sum(len(sources[k]["sources"]) for k in explicit) == 14
    prior, final = receipt("replay"), receipt("precision")
    assert not prior["passed"] and final["passed"]
    assert prior["drivers"]["sha256"] == final["drivers_sha256"]
    assert explicit == set(prior["regions"]) == set(final["regions"])
    assert {k for k, v in prior["regions"].items() if not v["new_file"]["pass_1e_4"]} == {
        "humboldt-bay",
        "bosporus",
    }
    for k in explicit:
        a, b = prior["regions"][k], final["regions"][k]
        assert a["times"] == 192 and b["samples"] == a["times"] * b["elements"]
        for key in ("ch_conc", "pool_c"):
            assert a[key]["max_scale_error"] <= 1e-6
            assert a[key]["samples"] == 192 * a[key]["n"]
            assert -1e-8 <= a[key]["corrected"]["min"] <= a[key]["corrected"]["max"] <= a["max_source"] + 1e-6
        assert b["extra_bytes"] == 2 * b["samples"] and b["max_error_all"] <= 1e-4
        assert b["controls_identical"] and b["vertical_check"] and b["pass_1e_4"]
