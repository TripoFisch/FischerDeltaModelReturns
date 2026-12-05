"""Conservative-proxy mixing, exact inverse and independent transport accounting."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/transport_followup.py"
SPEC = importlib.util.spec_from_file_location("transport_followup", PATH)
followup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(followup)


def test_conversion_is_monotone_continuous_invertible_and_has_dilute_limit():
    values = np.unique(np.r_[0., np.geomspace(1e-10, 52300., 5000), 250. - 1e-8, 250., 250. + 1e-8, 52300.])
    proxy = followup.to_kappa(values)
    assert np.all(np.diff(proxy) > 0)
    assert proxy[0] == 0
    assert proxy[-1] == pytest.approx(75636.)
    assert followup.to_kappa(1e-8) / 1e-8 == pytest.approx(1., abs=1e-10)
    assert followup.to_kappa(250.) == pytest.approx(261.4468629272319)
    assert followup.to_kappa(250. - 1e-8) == pytest.approx(followup.to_kappa(250. + 1e-8), abs=1e-7)
    np.testing.assert_allclose(followup.to_ec(proxy), values, rtol=1e-12, atol=1e-7)
    assert followup.to_ec(0.) == 0.
    for bad in (-1e-10, np.nan, np.inf, 52300.0001):
        with pytest.raises(ValueError, match="no clipping"):
            followup.to_kappa(bad)
    for bad in (-1e-10, np.nan, np.inf, 75636.0001):
        with pytest.raises(ValueError, match="no clipping"):
            followup.to_ec(bad)


def test_nonlinear_mixing_conserves_proxy_not_ec_and_bridge_is_explicit():
    endpoints = np.array([100., 25000.])
    original_ec_mean = endpoints.mean()
    physically_mixed_ec = float(followup.to_ec(followup.to_kappa(endpoints).mean()))
    assert physically_mixed_ec > original_ec_mean + 500.
    # Same two volumes and proxy input/output; conserving EC loses the proxy.
    assert followup.to_kappa(original_ec_mean) < followup.to_kappa(endpoints).mean()
    dilute = np.linspace(0, 250, 1000)
    deviation = followup.to_kappa(dilute) - dilute
    assert deviation.min() == 0.
    assert deviation.max() == pytest.approx(followup.GAP)


@pytest.mark.parametrize("law", ["soil-store", "salt-balance"])
def test_channel_only_conversion_rejects_stateful_land_without_mutation(law):
    from fdmr_plugins.transport import Network, Transport
    from fdmr_plugins.transport.land import Restart, SaltBalance, SoilStore

    initial = Transport(Network(2, [0], [1], [100.], [0.]), np.array([1000.]), conc=2000.)
    model = SoilStore(np.array([100.]), 300.) if law == "soil-store" else SaltBalance(1, 300.)
    if isinstance(model, SoilStore):
        model.initialize(np.array([2000.]))
    initial._land_restart = Restart(2, 0, 0, (("concentration_unit", "uS/cm"),), model)
    channel = initial.c.copy()
    taken = model.taken.copy()
    with pytest.raises(ValueError, match="consistent constituent warmup"):
        followup.converted_state(initial)
    np.testing.assert_array_equal(initial.c, channel)
    np.testing.assert_array_equal(model.taken, taken)
    if isinstance(model, SoilStore):
        np.testing.assert_array_equal(model.s, [200000.])


def test_independent_audit_matches_unmodified_transport_with_pool_and_wet_ground():
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import snapshot
    from test_forecast_origin import case
    water, src, grid, initial, _, _, given, held, _, last = case()
    records, original, final, _ = qd.run(water, src, grid, 0, last, given + held, start=snapshot(initial))
    # The fixture has external inflow, growing pool and genuinely wet ground.
    state = followup.audit_state(initial, "ec")
    rr, audited, end, _ = qd.run(water, src, grid, 0, last, given + held, start=state)
    np.testing.assert_array_equal(rr, records)
    np.testing.assert_array_equal(audited, original)
    np.testing.assert_array_equal(end.c, final.c)
    audit = followup.close_audit(end)
    assert abs(audit["independent_residual"]) < 1e-7
    assert abs(audit["difference_from_engine_in"]) < 1e-7
    assert abs(audit["difference_from_engine_out"]) < 1e-7
    assert abs(audit["water_residual_sum_m3"]) < 1e-7
    assert audit["water_maximum_step_residual_m3"] < 1e-7
    assert audit["maximum_internal_junction_imbalance_m3s"] < 1e-12


def test_constituent_pair_keeps_origin_and_water_and_accounts_for_all_paths():
    from fdmr_plugins.transport.assimilate import snapshot
    from test_forecast_origin import case, experiment
    water, src, grid, before, _, _, given, held, _, last = case()
    before.c[:] = [24000., 18000., 1000., 100.]
    before.cn[:] = [24000., 1000., 100.]
    after = snapshot(before)
    after.c *= .9
    original = experiment.state_digest(before)
    result, arrays = followup.propagate(water, src, grid, 0, last, before, after, given + held)
    assert experiment.state_digest(before) == original
    assert set(result) == {"ec_free", "ec_once", "kappa_free", "kappa_once"}
    assert not np.array_equal(arrays["ec_free"], arrays["kappa_free"])
    for branch in result.values():
        assert branch["origin_roundtrip_maximum_ec_error_uScm"] < 1e-6
        audit = branch["audit"]
        assert abs(audit["residual_over_throughput"]) < 1e-10
        assert abs(audit["alternate_residual"]) > 1.
        assert abs(audit["water_residual_sum_m3"]) < 1e-7
