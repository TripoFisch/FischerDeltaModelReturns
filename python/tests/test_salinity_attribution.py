import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location("test_attribution_"+name, ROOT / "tools/validation/salinity_attribution" / (name+".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


run, metrics = load("run"), load("metrics")


def test_fixed_origin_perturbation_preserves_volumes_and_accounts_inventory():
    from fdmr_plugins.transport import Network, Transport
    net = Network(2,[0],[1],[100.],[0.],cell_length=50.)
    original = Transport(net,np.array([10.]),conc=100.)
    before = original.mass()
    for factor in (.9,1.1):
        changed, increment = run.scaled_state(original,factor)
        assert changed.mass() == pytest.approx(before*factor)
        assert increment == pytest.approx(before*(factor-1))
        assert changed.added-original.added == pytest.approx(increment)
        np.testing.assert_array_equal(changed.v,original.v)
        assert original.mass() == before
    original._land_restart = object()
    with pytest.raises(ValueError,match="prescribed"):
        run.scaled_state(original,1.1)


def test_boundary_pair_does_not_mutate_other_sources_or_original():
    source=SimpleNamespace(boundary={0:np.array([100.,200.]),1:np.array([30.,40.])},conc={"river":np.array([5.,6.])})
    altered=run.scaled_boundary(source,0,1.1)
    np.testing.assert_allclose(altered.boundary[0],[110.,220.])
    np.testing.assert_array_equal(source.boundary[0],[100.,200.])
    np.testing.assert_array_equal(altered.boundary[1],source.boundary[1])
    np.testing.assert_array_equal(altered.conc["river"],source.conc["river"])


def test_mean_and_centered_error_decompose_without_hiding_bias():
    observed=np.array([10.,20.,15.,25.])
    result=metrics.errors(observed+8.,observed)
    assert result["bias"] == 8.
    assert result["centered_rmse"] == 0.
    assert result["rmse"]**2 == pytest.approx(result["bias"]**2+result["centered_rmse"]**2)


def test_phase_sign_amplitude_and_bias_are_separate_under_gaps():
    t=np.arange(1,1345)*900
    hours=t/3600
    omega=np.deg2rad(metrics.M2_SPEED_DEG_PER_HOUR)
    observed=500.+100.*np.cos(omega*hours)+20.*np.sin(2*np.pi*hours/24)
    model=750.+70.*np.cos(omega*(hours-1.25))+20.*np.sin(2*np.pi*hours/24)
    keep=np.arange(len(t))%7 != 0
    result=metrics.tidal(t[keep],model[keep],observed[keep])
    assert result["interpretable"]
    assert result["amplitude_ratio"] == pytest.approx(.7,abs=1e-10)
    assert result["peak_lag_hours_model_late_positive"] == pytest.approx(1.25,abs=1e-10)
    weak=metrics.tidal(t,500.+np.cos(omega*hours),500.+np.cos(omega*hours))
    assert not weak["interpretable"]
    assert weak["peak_lag_hours_model_late_positive"] is None


def test_all_variants_use_same_masks_and_signed_flow_regime():
    t=np.arange(1,1345)*900
    observed=np.full(len(t),10.)
    observed[:50]=np.nan
    branches={name:np.full(len(t),12.) for name in ('ec_free','boundary_low','boundary_high','initial_low','initial_high')}
    branches['boundary_high'][100]=np.nan
    flow=np.where(np.arange(len(t))%2,5.,-5.)
    result,mask=metrics.evaluate(t,observed,branches,flow)
    assert result['common_samples']==1293
    assert all(x['n']==1293 for x in result['branches'].values())
    assert not result['days'][0]['accepted']
    assert sum(result['regimes'][name]['common_samples'] for name in ('positive_channel_flow','negative_channel_flow','slack_channel_flow'))==1293
    assert result['sensitivity']['boundary_initial_cosine'] is None
