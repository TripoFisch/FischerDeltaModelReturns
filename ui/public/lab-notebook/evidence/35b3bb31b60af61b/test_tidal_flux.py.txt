"""Regression checks on signs, support, archived decisions and accounting."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
# Use local archived helper names even when the broader validation suite is collected.


def local(name):
    spec = importlib.util.spec_from_file_location("bay_tidal_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


feeder = local("tidal_feeder")


def test_largest_pulse_requires_reversal_and_does_not_cross_stagnation():
    assert feeder.largest_pulse([1,2,3],300.) == 0
    assert feeder.largest_pulse([-1,0,-3],300.) == 0
    assert feeder.largest_pulse([1,2,0,4,-3,1],300.) == 1200
    with pytest.raises(ValueError):
        feeder.largest_pulse([1,np.nan,-2],300.)


def test_taper_integral_is_independent_of_cell_boundaries():
    for volumes in ([4.], [1.,1.,2.], [1.8,.5,1.7]):
        v = np.array(volumes)
        w = feeder.taper(v,2.1)
        assert np.all((w >= 0) & (w <= 1)) and np.all(np.diff(w) <= 1.e-15)
        assert w @ v == pytest.approx(1.05)
    with pytest.raises(ValueError):
        feeder.taper(np.array([1.,0.,3.]),.5)


def test_snapshot_repeats_are_identical_after_repair():
    data = json.loads((HERE/'isolation.json').read_bytes())
    a,b = data['before'],data['after']
    assert a['loop']['parent_seconds'] > 0
    assert a['nov19']['reference_ec_sha256'] == b['nov19']['reference_ec_sha256']
    assert a['nov19']['repeat_cell_ec'] > 70.
    for r in b.values():
        assert all(v == 0. for k,v in r.items() if k.startswith(('repeat','parent_','unused_')))


def test_decomposition_sign_and_zero_closure():
    subprocess.run([sys.executable,'-B','-c',"""
from budget import change
a=change([100,1000],[100,1060],[10,10,140,80])
assert a['inward']==0.4 and a['export']==0.2 and a['closure']==0
b=change([100,1000],[101,1000],[0,0,0,0])
assert b['flagged'] and b['closure']<0
"""],cwd=HERE,check=True)


@pytest.mark.parametrize('tool',['budget','score','follow','judge'])
def test_frozen_reports(tool):
    subprocess.run([sys.executable,'-B',tool+'.py','--check'],cwd=HERE,check=True)

