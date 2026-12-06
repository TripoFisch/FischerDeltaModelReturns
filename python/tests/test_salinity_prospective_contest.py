import importlib.util
from pathlib import Path
import numpy as np
import pytest

path=Path(__file__).resolve().parents[2]/'tools/validation/salinity_prospective_contest/methods.py'
spec=importlib.util.spec_from_file_location('prospective_methods',path)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def test_event_latency_availability_and_flags_are_independent_gates():
    rows=[[100,20,None,100],[1800,30,None,5000],[3600,40,None,4000],[900,50,'P',900],[1200,-1,None,1200]]
    valid,reasons=m.accepted(rows,origin=3600,available_by=4000)
    assert valid==[rows[0]]
    assert reasons=={'after_availability_cutoff':1,'after_event_cutoff':1,'qa':2}

def test_baselines_cannot_peek_future_or_shift_missing_repeat_phase():
    origin=100800
    rows=[[t,float(t-origin),None,t] for t in range(origin-90000,origin+901,900)]
    for row in rows:row[1]+=1000
    # Use values in physical range while uniquely identifying each sample.
    for i,row in enumerate(rows):row[1]=float(i+100)
    targets=np.array([origin+900,origin+86400,origin+86400+900])
    b,r=m.baselines(rows,origin,targets,origin)
    assert b['persistence'][0]==rows[-4][1]
    assert np.isnan(b['previous_24h_repeat'][1])
    assert b['previous_24h_repeat'][0]==b['previous_24h_repeat'][2]
    assert r['mean_window_n']==98

def test_stale_persistence_and_insufficient_mean_stay_missing():
    b,_=m.baselines([[0,20,None,0]],origin=7200,targets=[8100],available_by=7200)
    assert all(np.isnan(a).all() for a in b.values())

def test_common_mask_excludes_unelapsed_and_any_branch_gap():
    t=np.array([900,1800,2700]);obs=np.ones((3,2));pred={'free':obs+2,'persistence':obs.copy(),'previous_24h_repeat':obs.copy(),'preceding_25h_mean':obs.copy()}
    pred['previous_24h_repeat'][0,1]=np.nan
    result,mask=m.score(t,obs,pred,['PCT','OBI'],0,1800)
    assert mask.tolist()==[[True,False],[True,True],[False,False]]
    assert result['pending_targets']==1 and result['common_pairs']==3
    assert result['harms'] and result['daily_means']==[]

def test_support_mismatch_fails_and_empty_is_not_zero_score():
    with pytest.raises(ValueError):m.score([1],np.ones((1,1)),{'free':np.ones((2,1))},['OBI'],0,1)
    result,_=m.score([1],np.ones((1,1)),{'free':np.full((1,1),np.nan)},['OBI'],0,1)
    assert result['panels'][0]['scores']=={}

def test_native_template_rejects_long_interior_gap_even_with_fresh_last_row():
    origin=172800
    rows=[{'utc':t,'source_value':123.,'retained':True} for t in range(origin-2*86400,origin-1799,900) if not origin-70000<t<origin-40000]
    with pytest.raises(ValueError,match='exceeds6h'):m.native_template(rows,origin)

def test_native_template_uses_earlier_raw_value_and_preserves_phase():
    origin=172800
    rows=[{'utc':t,'source_value':float(t//900),'retained':True} for t in range(origin-2*86400,origin-1799,900) if t!=origin-3600]
    t,v,f=m.native_template(rows,origin)
    assert v[list(t).index(origin-3600)]==(origin-4500)//900
    assert f[-1]['age_s']==1800 and f[-1]['source_time']==origin-1800
    assert t[0]==origin-86400+900 and t[-1]==origin

def test_native_template_refuses_backfill_and_postcutoff_rows():
    with pytest.raises(ValueError,match='backfill'):m.native_template([{'utc':100000,'source_value':3.,'retained':True}],172800)
    with pytest.raises(ValueError,match='latency'):m.native_template([{'utc':172800,'source_value':3.,'retained':True}],172800)

@pytest.fixture
def audit_cli(monkeypatch):
    spec=importlib.util.spec_from_file_location('prospective_audit_cli',path.with_name('audit.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    monkeypatch.setattr(module,'audit',lambda folder:{'status':'pass','folder':str(folder)})
    return module

@pytest.mark.parametrize('flags',[[],['--check'],['--no-write']])
def test_audit_cli_never_changes_existing_receipt_by_default(audit_cli,tmp_path,flags):
    receipt=tmp_path/'audit.json';receipt.write_bytes(b'canonical immutable receipt\n')
    before={p.name:p.read_bytes() for p in tmp_path.iterdir()}
    audit_cli.main([str(tmp_path),*flags])
    assert {p.name:p.read_bytes() for p in tmp_path.iterdir()}==before

def test_audit_cli_new_receipt_requires_explicit_unused_path(audit_cli,tmp_path):
    canonical=tmp_path/'audit.json';canonical.write_bytes(b'original\n')
    with pytest.raises(SystemExit):audit_cli.main([str(tmp_path),'--receipt',str(canonical)])
    assert canonical.read_bytes()==b'original\n'
    destination=tmp_path/'new-check.json'
    audit_cli.main([str(tmp_path),'--receipt',str(destination)])
    assert destination.exists() and canonical.read_bytes()==b'original\n'
