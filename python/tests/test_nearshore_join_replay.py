"""Research controls retain location, state labels, mixing and exact support."""
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

pytest.importorskip('fdmr_py')
ROOT = Path(__file__).resolve().parents[2]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT/'tools/validation/nearshore_join'/file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


r = load('reconstruct', 'reconstruct.py')
b = load('nearshore_build_test', 'build_branches.py')


def test_reconstruction_parity_rejects_unequal_support_and_nonfinite_values():
    h = {0: {k: np.array([1., 2.]) for k in r.CORE}}
    with pytest.raises(ValueError, match='identical hourly support'):
        r.parity(h, {})
    bad = {0: {k: np.array([1., np.nan]) for k in r.CORE}}
    with pytest.raises(ValueError, match='Nonfinite'):
        r.parity(h, bad)


def test_reconstruction_parity_keeps_declared_tolerance_and_node_mapping():
    h = {0: {k: np.array([1., 2., 3.]) for k in r.CORE}}
    observed = {0: {k: np.array([3., 1.]) for k in r.CORE}}
    assert all(x['gate_1e_4'] for x in r.parity(h, observed, [2, 0]).values())
    observed[0]['u'][1] += 2e-4
    assert not r.parity(h, observed, [2, 0])['u']['gate_1e_4']


def test_restored_bay_triangles_keep_existing_mouth_storage_and_mixing():
    full = b.bm.Coarse(fine_node=np.arange(4), lon=np.array([0., 1., 0., 1.]), lat=np.array([0., 0., 1., 1.]),
        x=np.array([0., 100., 0., 100.]), y=np.array([0., 0., 100., 100.]),
        tri=np.array([[0, 1, 2], [1, 3, 2]]), depth=np.ones(4)*5,
        el_owner=np.arange(4), node_owner=np.arange(4), el_area=np.ones(4), node_area=np.ones(4)*100,
        node_depth=np.ones(4)*5)
    old = {'x': [0., 0., 100.], 'y': [100., 0., 0.], 'triangles': [[1, 2, 0]],
           'diffusivity_m2s': [30., 10., 20.], 'mouth': {'inside': '1', 'bays': {'of': '4'}},
           'storage': [{'node': 0, 'reach_m': 10., 'levels': [0., 1.], 'volumes': [0., 50.]}]}
    h = {0: {'u': np.ones(4), 'v': np.zeros(4), 'level': np.zeros(4)}}
    g, hh, used, detail = b.new_bay_geometry(full, np.array([True, True]), old, {'open': np.array([[0, 1], [1, 3]])}, h)
    assert used.tolist() == [0, 1, 2, 3]
    assert g['diffusivity_m2s'][:3] == [10., 20., 30.]
    assert np.isfinite(g['diffusivity_m2s'][3]) and g['diffusivity_m2s'][3] > 0
    assert g['mouth']['inside'] == '10' and g['mouth']['bays']['of'] == '40'
    assert g['storage'][0]['node'] == 2 and g['storage'][0]['volumes'] == [0., 50.]
    assert detail['new_nodes'] == 1
    np.testing.assert_array_equal(hh[0]['u'], h[0]['u'])


def test_core_writer_preserves_decoded_values_and_rejects_time_gaps(tmp_path):
    h = {t: {k: np.array([1.1234567, -0.8765432], np.float32) for k in r.CORE} for t in [0, 3600]}
    receipt = b.write_core(tmp_path/'valid', 'bay', h)
    assert len(receipt) == 1 and max(receipt[0]['roundtrip_error'].values()) == 0
    with pytest.raises(ValueError, match='missing source hours'):
        b.write_core(tmp_path/'invalid', 'bay', {0: h[0], 7200: h[3600]})
