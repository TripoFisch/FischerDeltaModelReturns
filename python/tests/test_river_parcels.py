"""Exercise the browser's river tracer, including its mass handoff."""
import pytest

fdmr = pytest.importorskip("fdmr_py")


def field(tmp_path, velocity=1.0, storage=None):
    fields = [("velocity", "m/s", False, [velocity] * 3),
              ("volume", "m3", False, [100000.0] * 3),
              ("dispersion", "m2/s", False, [0.0] * 3)]
    if storage is not None:
        fields.append(("storage_ratio", "1", False, [storage] * 3))
    path = tmp_path / "flow.fdf"
    fdmr.write_field_file(str(path), "river", 1, 1, 1, 3, 0, 3600, fields)
    return path


def test_river_engine_exports_the_whole_pulse_and_balances_mass(tmp_path):
    tracer = fdmr.RiverParcels([0.0], [1000.0], [100.0], 0.0, 9)
    tracer.load_day(str(field(tmp_path)))
    tracer.add_release(100.0, 0.0, 200.0, 100, 600.0)
    tracer.step_to(1600.0)
    out = tracer.take_outflow()
    assert len(out) == 100
    assert sum(m for _, m in out) == pytest.approx(200)
    assert min(t for t, _ in out) == pytest.approx(900, abs=60)
    assert max(t for t, _ in out) == pytest.approx(1500, abs=60)
    balance = tracer.mass_balance()
    assert balance["released"] == pytest.approx(200)
    assert balance["past_end"] == pytest.approx(200)
    assert balance["in_water"] == pytest.approx(0)
    assert tracer.take_outflow() == []


def test_river_engine_uses_changing_fields_and_reports_censored_mass(tmp_path):
    path = tmp_path / "flow.fdf"
    fdmr.write_field_file(str(path), "river", 1, 1, 1, 3, 0, 3600,
        [("velocity", "m/s", False, [0.0, 1.0, 1.0]),
         ("volume", "m3", False, [1000000.0] * 3),
         ("dispersion", "m2/s", False, [0.0] * 3)])
    tracer = fdmr.RiverParcels([0.0], [10000.0], [100.0], 0.0, 9)
    tracer.load_day(str(path))
    tracer.add_release(0.0, 0.0, 100.0, 10)
    tracer.step_to(3600.0)
    positions, concentrations = tracer.parcels()
    # Integrating the ramp gives about 1.8 km, not 0 or 3.6 km.
    assert all(1700 < x < 1900 for x in positions)
    assert all(c == pytest.approx(0.0001) for c in concentrations)
    assert tracer.mass_balance()["in_water"] == pytest.approx(100)
    assert tracer.mass_balance()["past_end"] == 0


@pytest.mark.parametrize("starts,ends,widths", [([], [], []), ([0], [0], [2]),
    ([0, 2], [1, 3], [2, 2]), ([0], [1], [float("nan")])])
def test_invalid_river_geometry_is_rejected(starts, ends, widths):
    with pytest.raises(ValueError):
        fdmr.RiverParcels(starts, ends, widths, 0.0, 1)


def test_discrete_hydrograph_preserves_mass_and_timing(tmp_path):
    tracer = fdmr.RiverParcels([0.0], [1000.0], [100.0], 0.0, 9)
    tracer.load_day(str(field(tmp_path)))
    tracer.add_hydrograph(100.0, [0.0, 120.0, 900.0], [2.0, 3.0, 7.0])
    tracer.step_to(1200.0)
    outflow = tracer.take_outflow()
    assert [t for t, _ in outflow] == pytest.approx([900.0, 1020.0])
    assert [m for _, m in outflow] == pytest.approx([2.0, 3.0])
    assert tracer.mass_balance()['in_water'] == pytest.approx(7.0)
    tracer.step_to(1900.0)
    assert tracer.take_outflow() == [(1800.0, 7.0)]
    assert tracer.mass_balance()['past_end'] == pytest.approx(12.0)


@pytest.mark.parametrize('times,masses', [([], []), ([0], []), ([120, 0], [1, 1]),
    ([0, float('nan')], [1, 1]), ([0, 60], [1, -1]), ([-1], [1])])
def test_invalid_hydrograph_is_rejected_atomically(tmp_path, times, masses):
    tracer = fdmr.RiverParcels([0.0], [1000.0], [100.0], 0.0, 9)
    tracer.load_day(str(field(tmp_path)))
    with pytest.raises(ValueError):
        tracer.add_hydrograph(0.0, times, masses)
    tracer.step_to(3000.0)
    assert tracer.mass_balance()['released'] == 0.0
