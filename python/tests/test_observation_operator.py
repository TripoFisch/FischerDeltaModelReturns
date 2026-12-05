import math

import numpy as np
import pytest

from fdmr_plugins.transport import Network, Transport
from fdmr_plugins.transport.assimilate import Assimilation
from fdmr_plugins.transport.observation import sample, station


def fixture():
    net = Network(3, [0, 1], [1, 2], [400., 400.], [0., 0.], cell_length=100., pools=1)
    tr = Transport(net, np.array([4000., 4000.]), pool_volume=np.array([2000.]))
    tr.c[:] = [10., 20., 30., 40., 50., 60., 70., 80.]
    tr.cn[:] = [2., 100., 9.]
    tr.cp[:] = 13.
    return tr


def test_legacy_interpolation_remains_exact_including_endpoints_and_clamping():
    tr = fixture()
    for c in (0, 1):
        for x in (-20., 0., 20., 50., 100., 200., 350., 380., 400., 420.):
            expected = float(np.interp(x, [0., 50., 150., 250., 350., 400.],
                [tr.cn[tr.net.up[c]], *tr.channel_conc(c), tr.cn[tr.net.down[c]]]))
            assert tr.at(c, x) == expected
            assert sample(tr, ('g', c, x)) == expected


def test_channel_cell_and_junction_are_distinct_without_mutating_inventory():
    tr = fixture()
    before = (tr.c.copy(), tr.cn.copy(), tr.mass(), tr.inn, tr.out, tr.added)
    assert tr.at(0, 400., operator='channel_cell') == 40.
    assert tr.at(1, 0., operator='channel_cell') == 50.
    assert tr.at(0, 400., operator='junction') == 100.
    assert tr.at(1, 0., operator='junction') == 100.
    assert tr.at(0, 100., operator='channel_cell') == 20.
    np.testing.assert_array_equal(tr.c, before[0])
    np.testing.assert_array_equal(tr.cn, before[1])
    assert (tr.mass(), tr.inn, tr.out, tr.added) == before[2:]


@pytest.mark.parametrize('channel,x,mode', [(0, 100., 'junction'),(0,-1.,'channel_cell'),
    (0,401.,'channel_cell'),(0,float('nan'),'channel_cell'),(-1,0.,'junction'),
    (2,0.,'junction'),(0,0.,'unknown'),(.5,0.,'channel_cell')])
def test_explicit_operator_rejects_ambiguous_or_invalid_location(channel,x,mode):
    with pytest.raises(ValueError):
        fixture().at(channel,x,operator=mode)


def test_explicit_pool_and_station_contract():
    tr=fixture()
    assert sample(tr, station(('pool','pool',0,'pool_mean'),tr.net)) == 13.
    assert station(('old',0,400.),tr.net) == ('old',0,400.)
    with pytest.raises(ValueError):
        sample(tr,('pool','pool',0,'junction'))


def test_assimilation_innovations_use_declared_operator_and_retains_default():
    tr=fixture()
    obs=np.array([[80.]])
    legacy=Assimilation(tr.net,[('g',0,400.)],obs,[],1)
    cell=Assimilation(tr.net,[('g',0,400.,'channel_cell')],obs,[],1)
    legacy.need[:]=True
    cell.need[:]=True
    legacy(0,tr)
    cell(0,tr)
    assert legacy.innovations(0)[0][0] == pytest.approx(math.log(.8))
    assert cell.innovations(0)[0][0] == pytest.approx(math.log(2.))
    np.testing.assert_array_equal(legacy.gain.cells,cell.gain.cells)
    assert tr.added == 0.


def test_assimilation_validates_explicit_index_before_legacy_coercion():
    tr=fixture()
    with pytest.raises(ValueError,match='integer'):
        Assimilation(tr.net,[('bad',.5,0.,'junction')],np.array([[1.]]),[],1)
    with pytest.raises(ValueError,match='channel locations'):
        Assimilation(tr.net,[('pool','pool',0,'pool_mean')],np.array([[1.]]),[],1)
    old=Assimilation(tr.net,[('old','0',400.)],np.array([[1.]]),[],1)
    assert old.points==[('old',0,400.)]


def test_driver_samples_explicit_endpoints_without_changing_the_run():
    pytest.importorskip('fdmr_py')
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.assimilate import snapshot
    from fdmr_plugins.transport.state import State
    net=Network(3,[0,1],[1,2],[400.,400.],[0.,0.],cell_length=100.)
    tr=Transport(net,np.array([4000.,4000.]))
    tr.c[:]=[10.,20.,30.,40.,50.,60.,70.,80.]
    tr.cn[:]=[2.,100.,9.]
    water=State(0,1.,np.zeros((3,2,2)),np.full((3,2),4000.),np.zeros((3,0)),
                np.zeros((3,0)),np.zeros((3,0)))
    grid=qd.Grid(net,[0,1,2],[1,2],[],[],np.array([],dtype=int),np.array([],dtype=bool),[],
                 np.array([400.,400.])/.3048,0,1)
    src=qd.Sources({}, {}, [])
    points=[('legacy',0,400.),('junction',0,400.,'junction'),('cell',0,400.,'channel_cell')]
    rec,values,final,check=qd.run(water,src,grid,0,2,points,start=snapshot(tr),every=1)
    _,old,control,control_check=qd.run(water,src,grid,0,2,points[:1],start=snapshot(tr),every=1)
    np.testing.assert_array_equal(values[:,0],old[:,0])
    np.testing.assert_array_equal(values[:,0],values[:,1])
    assert values[-1,2]==final.channel_conc(0)[-1]
    np.testing.assert_array_equal(final.c,control.c)
    assert check==control_check and len(rec)==2


def test_research_controls_do_not_read_future_targets():
    import importlib.util
    from pathlib import Path
    path=Path(__file__).resolve().parents[2]/'tools/validation/salinity_operator/run.py'
    spec=importlib.util.spec_from_file_location('operator_test_run',path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    obs=np.full((1000,1),np.nan);obs[0:501:3,0]=np.arange(167)+100.
    # Origin is exactly on the 15-minute observation grid.
    a=mod.baseline_arrays(obs,498,300)
    obs[499:]=1e12
    b=mod.baseline_arrays(obs,498,300)
    for key in a:np.testing.assert_array_equal(a[key],b[key])
    assert a['persistence'][0,0]==266.
    assert a['previous_24h_repeat'][0,0]==171.


def test_explicit_station_config_rejects_distance_before_legacy_clamping():
    pytest.importorskip('fdmr_py')
    from types import SimpleNamespace
    from fdmr_runner.assimilation import points
    net=fixture().net
    grid=SimpleNamespace(net=net,channel_ids=[1,2],lengths_ft=np.asarray(net.length)/.3048)
    old={'name':'g','site':'g','channel':1,'distance':2000.}
    point,_,_=points([old],grid,None)
    assert point[0][2]==400.
    with pytest.raises(ValueError,match='within'):
        points([{**old,'operator':'channel_cell'}],grid,None)
    explicit,_,_=points([{**old,'distance':'length','operator':'junction'}],grid,None)
    assert explicit==[('g',0,400.,'junction')]


@pytest.mark.parametrize('initial_concentration,incoming_concentration',[(7.,7.),(10.,20.)])
def test_isolated_pool_external_exchange_conserves_constituent(initial_concentration,incoming_concentration):
    from fdmr_plugins.transport import Water
    net=Network(2,[0],[1],[100.],[0.],pools=1)
    tr=Transport(net,np.array([1000.]),pool_volume=np.array([1000.]),conc=initial_concentration)
    initial=tr.mass()
    water=Water(10.,np.array([1000.]),np.zeros((1,2)),pool_volume=np.array([1010.]),
        pool_inflow=np.array([2.]),pool_load=np.array([2.*incoming_concentration]),pool_outflow=np.array([1.]))
    tr.step(water)
    expected=(1000.*initial_concentration+10.*(2.*incoming_concentration-initial_concentration))/1010.
    assert tr.cp[0]==pytest.approx(expected,rel=1e-12)
    assert tr.mass()-initial==pytest.approx(tr.inn-tr.out,abs=1e-9)
    assert np.isfinite(tr.cp).all()
