import importlib.util
from pathlib import Path
import numpy as np
import pytest


def load(name):
    p=Path(__file__).with_name(name+'.py');spec=importlib.util.spec_from_file_location('e3_eval_'+name,p)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module


def test_hi_lo_preserves_small_differences_on_large_streamfunction_offsets():
    writer=load('write_candidate')
    source=np.array([1e8+.003,1e8+.006,-1e8-.002,0.,1e-8])
    hi,lo=writer.split64(source)
    assert hi.dtype==lo.dtype==np.float32
    assert hi[0]==hi[1]
    np.testing.assert_allclose((hi.astype(float)+lo)[1]-(hi.astype(float)+lo)[0],source[1]-source[0],atol=2e-8)


def test_full_clock_and_final_bubble_are_required():
    writer=load('write_candidate');times=np.arange(337)*3600;p=np.ones((337,2));b=np.zeros_like(p)
    writer.validate(times,p,b,times,2)
    b[-1,0]=1
    with pytest.raises(ValueError,match='final bubble'):writer.validate(times,p,b,times,2)
    with pytest.raises(ValueError,match='hourly knots'):writer.validate(times[::2],p[::2],b[::2],times,2)


def test_release_cohort_cannot_hide_one_phase_or_seed():
    prepare=load('prepare_replays')
    rows=[dict(branch='control',site=s,phase_hour=h,mode=m,seed=seed,duration_h=336-h)
          for s in ['chipps','delta','richmond_deep','gate_inside'] for h in [0,6,12,18]
          for m,seeds in [('diffusive',[2027,2028,2029]),('advection',[2027])] for seed in seeds]
    assert len(prepare.cohort(rows))==64
    with pytest.raises(ValueError,match='64 fixed'):prepare.cohort(rows[:-1])
    with pytest.raises(ValueError,match='64 fixed'):prepare.cohort(rows[:-1]+[rows[0]])


def sampler_case():
    model=load('sampler');t=np.arange(3)*3600;xy=np.array([[0.,0.],[1.,0.],[0.,1.]])
    tri=np.array([[0,1,2]]);depth=np.full(3,2.);level=np.arange(3)[:,None]*np.ones((1,3))
    zero=np.zeros((3,3));psi=np.tile(xy[:,1],(3,1))
    return model.Sampler(t,xy,tri,depth,level,zero,zero,psi,zero,zero,zero)


def test_rational_point_velocity_and_time_mean_are_not_nodal_reprojections():
    sampler=sampler_case();triangle=np.array([0]);w=np.full((1,3),1/3)
    velocity,h=sampler.at(1800,triangle,w)
    np.testing.assert_allclose(velocity,[1/2.5]);np.testing.assert_allclose(h,[2.5])
    actual=sampler.mean(0,3600,triangle,w)
    np.testing.assert_allclose(actual,[np.log(3/2)],rtol=0,atol=2e-13)
    assert not np.isclose(actual[0],(.5+1/3)/2)


def test_temporal_bubble_reproduces_quadratic_flux_at_fixed_fractions():
    sampler=sampler_case();sampler.psi[:]=0
    sampler.bubble[0]=sampler.xy[:,1]
    for fraction in [0,.25,.5,.75,1]:
        uv,h=sampler.at(fraction*3600,np.array([0]),np.full((1,3),1/3))
        np.testing.assert_allclose(uv*h,[4*fraction*(1-fraction)],atol=1e-14)
    with pytest.raises(ValueError,match='endpoint hold'):sampler.at(-1,np.array([0]),np.full((1,3),1/3))


def test_disabled_candidate_and_same_increment_in_each_view():
    sampler=sampler_case();triangle=np.array([0]);w=np.full((1,3),1/3)
    raw=sampler.at(1800,triangle,w,corrected=False)[0]
    np.testing.assert_array_equal(raw,[0])
    view=sampler.base+(.2+.3j)
    corrected=sampler.at(1800,triangle,w)[0]
    np.testing.assert_allclose(sampler.at(1800,triangle,w,view=view)[0]-corrected,[.2+.3j])


def test_f32_view_is_widened_before_fractional_native_time_interpolation():
    sampler=sampler_case();view=np.array([[.10000001+.30000001j]*3,[.20000003+.40000003j]*3,[.7+.8j]*3],dtype=np.complex64)
    weights=np.full((1,3),1/3)
    actual=sampler.at(900,np.array([0]),weights,view=view,corrected=False)[0]
    wide=view.astype(np.complex128);expected=np.sum((.75*wide[0]+.25*wide[1])*weights,axis=1)
    np.testing.assert_allclose(actual,expected,rtol=0,atol=1e-15)


def ledger_row():
    score=load('score_replays')
    row={k:0 for k in score.LEDGER}
    row.update(t=3600,hours=1,released=4096,accounted=4096,in_water=4096,
               meshes=[dict(in_water=3996,inside_mouth=3900,released=4096,handed_on=100),dict(in_water=100,inside_mouth=0,released=150,handed_on=50)],
               networks=[dict(in_water=0)],golden_gate={k:0 for k in score.CUMULATIVE})
    row['golden_gate'].update(now_san_pablo=0,now_suisun_carquinez=0,sample_s=300)
    return row


def test_mass_and_complete_clock_are_not_optional_score_filters():
    score=load('score_replays');row=ledger_row();score.audit([row],1,0)
    row['lost_at_join']=1;row['in_water']-=1
    with pytest.raises(ValueError,match='join mass'):score.audit([row],1,0)
    with pytest.raises(ValueError,match='hourly support'):score.audit([],1,0)


def test_current_outside_excludes_censored_exterior_mass():
    score=load('score_replays');row=ledger_row();row['mesh_to_sea']=20
    value=score.metrics(row)
    assert value['current_outside_gate']==196/4096
    assert value['outside_or_exited_model']==216/4096
    assert value['coast_entry_gross_mass']==150


def test_radar_candidate_failure_cannot_remove_observed_rows():
    score=load('score_radar');t=np.arange(24)*3600
    data=dict(t=t,lat=np.array([0.]),lon=np.array([0.]),mask=np.ones((24,1),bool),
              observation=np.ones((24,1),complex),repeat24h=np.ones((24,1),complex),
              model_control=np.ones((24,1),complex),model_E3=np.ones((24,1),complex))
    plan=dict(inputs=dict(start_utc='1970-01-01T00:00:00Z',end_utc='1970-01-02T00:00:00Z'),blocks=[],regions=dict(all=[-1,1,-1,1]))
    result=score.panel(data,plan)
    assert result['all_models']['all']['all']['pairs']==24
    data['model_E3'][0,0]=np.nan
    with pytest.raises(ValueError,match='cannot censor'):score.panel(data,plan)


def test_temporal_screen_is_mean_absolute_not_cancellation_or_maximum():
    score=load('score_convergence');coarse=np.zeros(336);fine=coarse.copy();fine[0]=.25
    d=score.difference(coarse,fine)
    assert d['maximum_absolute']==.25
    assert d['time_mean_absolute']==.25/336
    assert score.passes(.001,d['time_mean_absolute'])
    assert not score.passes(.001,.004)
    assert not score.passes(.02,.006)


def physical_receipt():
    times=np.arange(337)*3600;rows=[]
    for i,t in enumerate(times):
        for f in ([0.,.25,.5,.75] if i<336 else [0.]):
            rows.append(dict(hour_index=i,fraction=f,time=float(t+f*3600),passed=True,
                             **{mode:dict(gates=dict(flux=True,speed=True,gradient=True,tangent_jump=True)) for mode in ['float64','serialized_hi_lo']}))
    rows[3]['float64']['gates']['gradient']=False;rows[3]['passed']=False
    return dict(completed=True,declared_points=1345,coefficient_failures=[],native_candidate_eligible=False,rows=rows),times


def test_rejected_diagnostic_cannot_silently_become_eligible():
    writer=load('write_candidate');receipt,times=physical_receipt()
    with pytest.raises(ValueError,match='default candidate'):writer.eligibility(receipt,False,times)
    status=writer.eligibility(receipt,True,times)
    assert status['promotion_forbidden'] and status['native_candidate_eligible'] is False
    assert status['mode']=='rejected_diagnostic' and len(status['failed_physical_points'])==1


@pytest.mark.parametrize('defect',['flux','speed','support','coefficients'])
def test_rejected_diagnostic_still_refuses_invalid_flux_speed_or_support(defect):
    writer=load('write_candidate');receipt,times=physical_receipt()
    if defect in ['flux','speed']:receipt['rows'][4]['serialized_hi_lo']['gates'][defect]=False
    elif defect=='support':receipt['rows'].pop()
    else:receipt['coefficient_failures']=[dict(stage='knot',index=0)]
    with pytest.raises(ValueError):writer.eligibility(receipt,True,times)
