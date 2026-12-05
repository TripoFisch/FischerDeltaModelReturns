"""Shared budget arithmetic and non-interrupting installation lifecycle."""
import copy
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import pytest

PATH=Path(__file__).resolve().parents[2]/'runner/compute/resource_profile.py'
spec=importlib.util.spec_from_file_location('fdmr_shared_resource_profile',PATH)
profile_tool=importlib.util.module_from_spec(spec)
spec.loader.exec_module(profile_tool)


@pytest.fixture
def profile():
    return json.loads(profile_tool.PROFILE.read_text())


def test_budget_keeps_weather_queue_and_container_reserve(profile):
    profile_tool.validate(profile)
    assert sum(g['memory_max_gib'] for g in profile['groups'].values())==32
    assert sum(g['cpus'] for g in profile['groups'].values())==10
    assert profile['container_memory_gib']-profile['parent']['memory_max_gib']==4
    profile_tool.job_budget(profile,1,8,1,occupied_cpus=1,occupied_memory_gib=8)
    profile_tool.job_budget(profile,8,12,8)
    for request in [(1,32,1,0,0),(1,8,1,2,16),(9,1,9,0,0),(2,1,4,0,0)]:
        with pytest.raises(ValueError):profile_tool.job_budget(profile,*request)


@pytest.mark.parametrize('bad', ['memory','cpu','reserve','threads','nan','name','unknown_env'])
def test_invalid_aggregate_profiles_fail_closed(profile,bad):
    p=copy.deepcopy(profile)
    if bad=='memory':p['groups']['research']['memory_max_gib']=23
    if bad=='cpu':p['groups']['research']['cpus']=9
    if bad=='reserve':p['container_memory_gib']=35
    if bad=='threads':p['numerical_threads']['OPENBLAS_NUM_THREADS']=4
    if bad=='nan':p['groups']['research']['cpus']=float('nan')
    if bad=='name':p['groups']['research']['unit']='../../escape.slice'
    if bad=='unknown_env':p['numerical_threads']['OTHER']=1
    with pytest.raises(ValueError):profile_tool.validate(p)


def test_durable_slices_place_all_work_under_parent_and_disable_nested_threads(profile):
    files=profile_tool.render(profile)
    parent=files['/etc/systemd/system/fdmr.slice']
    assert 'CPUQuota=1000%' in parent and f'MemoryMax={32*profile_tool.GIB}' in parent
    for kind,service in [('queue','fdmr-compute@.service'),('weather','fdmr-gefs-collect.service')]:
        body=files[f'/etc/systemd/system/{service}.d/50-shared-resources.conf']
        assert f'Slice=fdmr-{kind}.slice' in body
        assert 'MemorySwapMax=0' in body
        for key in profile['numerical_threads']:assert f'Environment={key}=1\n' in body
    for name in ['fdmr-research.slice','fdmr-research-hour.slice']:
        body=files['/etc/systemd/system/'+name]
        assert 'CPUQuota=800%' in body and f'MemoryMax={22*profile_tool.GIB}' in body


def test_retained_exited_research_is_not_running_but_worker_or_jobs_block(tmp_path,monkeypatch):
    monkeypatch.setattr(profile_tool,'workers',lambda:[])
    monkeypatch.setattr(profile_tool,'show',lambda _:dict(ActiveState='active',SubState='exited',TasksCurrent='0'))
    profile_tool.quiescent(tmp_path)
    monkeypatch.setattr(profile_tool,'show',lambda _:dict(TasksCurrent='1'))
    with pytest.raises(ValueError,match='Research processes'):profile_tool.quiescent(tmp_path)
    monkeypatch.setattr(profile_tool,'show',lambda _:dict(TasksCurrent='0'))
    job=tmp_path/'jobs'/'one';job.mkdir(parents=True);(job/'status.json').write_text('{"status":"running"}')
    with pytest.raises(ValueError,match='queued/running'):profile_tool.quiescent(tmp_path)
    (job/'status.json').write_text('{"status":"succeeded"}')
    monkeypatch.setattr(profile_tool,'workers',lambda:[{'ActiveState':'active'}])
    with pytest.raises(ValueError,match='Drain and stop'):profile_tool.quiescent(tmp_path)


def fake_apply(monkeypatch,tmp_path):
    calls=[]
    monkeypatch.setattr(profile_tool,'os',SimpleNamespace(name='posix',geteuid=lambda:0))
    monkeypatch.setattr(profile_tool,'verify_main',lambda *a:{'source_commit':'a'*40})
    monkeypatch.setattr(profile_tool,'quiescent',lambda *a,**k:None)
    monkeypatch.setattr(profile_tool,'anonymous_memory',lambda:1000)
    monkeypatch.setattr(profile_tool,'run',lambda *args:calls.append(args) or '')
    monkeypatch.setattr(profile_tool,'RECEIPT',tmp_path/'applied.json')
    monkeypatch.setattr(profile_tool,'ROOT',tmp_path)
    return calls


def test_gefs_timeout_restores_timer_without_killing_collector(profile,monkeypatch,tmp_path):
    calls=fake_apply(monkeypatch,tmp_path)
    monkeypatch.setattr(profile_tool,'show',lambda _:dict(ActiveState='active'))
    with pytest.raises(TimeoutError,match='not killed'):
        profile_tool.apply(profile,tmp_path,'a'*40,tmp_path,0)
    assert calls==[('systemctl','stop','fdmr-gefs-collect.timer'),('systemctl','start','fdmr-gefs-collect.timer')]
    assert not (tmp_path/'applied.json').exists()


def test_main_verification_failure_cannot_pause_or_install(profile,monkeypatch,tmp_path):
    calls=fake_apply(monkeypatch,tmp_path)
    def fail(*args):raise ValueError('not main')
    monkeypatch.setattr(profile_tool,'verify_main',fail)
    with pytest.raises(ValueError,match='not main'):profile_tool.apply(profile,tmp_path,'a'*40,tmp_path,0)
    assert not calls


def test_large_anonymous_memory_rejects_before_timer_mutation(profile,monkeypatch,tmp_path):
    calls=fake_apply(monkeypatch,tmp_path)
    monkeypatch.setattr(profile_tool,'anonymous_memory',lambda:32*profile_tool.GIB)
    with pytest.raises(ValueError,match='Anonymous'):profile_tool.apply(profile,tmp_path,'a'*40,tmp_path,0)
    assert not calls


def test_success_records_limits_and_does_not_restart_workers(profile,monkeypatch,tmp_path):
    calls=fake_apply(monkeypatch,tmp_path)
    monkeypatch.setattr(profile_tool,'show',lambda unit:dict(ActiveState='active' if unit.endswith('.timer') else 'inactive'))
    path=tmp_path/'fdmr.slice'
    monkeypatch.setattr(profile_tool,'render',lambda _: {str(path):'[Slice]\nMemoryMax=1\n'})
    monkeypatch.setattr(profile_tool,'effective',lambda _: {'verified':True})
    result=profile_tool.apply(profile,tmp_path,'a'*40,tmp_path,0)
    assert result['effective']=={'verified':True}
    assert result['queue_workers_restarted'] is False
    assert json.loads((tmp_path/'applied.json').read_text())['main_verification']['source_commit']=='a'*40
    assert calls[-1]==('systemctl','start','fdmr-gefs-collect.timer')
    assert all('fdmr-compute@1.service' not in call for call in calls)


def test_installer_cannot_verify_different_tree(monkeypatch,tmp_path):
    with pytest.raises(ValueError,match='same complete source tree'):
        profile_tool.verify_main(tmp_path,'a'*40)


def test_install_failure_also_restores_gefs_timer(profile,monkeypatch,tmp_path):
    calls=fake_apply(monkeypatch,tmp_path)
    monkeypatch.setattr(profile_tool,'show',lambda unit:dict(ActiveState='active' if unit.endswith('.timer') else 'inactive'))
    def fail(*args):raise OSError('disk unavailable')
    monkeypatch.setattr(profile_tool,'render',fail)
    with pytest.raises(OSError,match='disk unavailable'):
        profile_tool.apply(profile,tmp_path,'a'*40,tmp_path,0)
    assert calls[-1]==('systemctl','start','fdmr-gefs-collect.timer')


@pytest.mark.parametrize('commit', [None,'main','a'*39,'A'*40])
def test_apply_requires_explicit_full_commit_before_any_system_call(profile,monkeypatch,tmp_path,commit):
    calls=fake_apply(monkeypatch,tmp_path)
    with pytest.raises(ValueError,match='explicit full lowercase'):
        profile_tool.apply(profile,tmp_path,commit,tmp_path,0)
    assert not calls


def test_timer_stop_error_still_attempts_restoration(profile,monkeypatch,tmp_path):
    calls=fake_apply(monkeypatch,tmp_path)
    monkeypatch.setattr(profile_tool,'show',lambda _:dict(ActiveState='active'))
    def fail_stop(*args):
        calls.append(args)
        if args[:2]==('systemctl','stop'):raise TimeoutError('stop acknowledgement timed out')
        return ''
    monkeypatch.setattr(profile_tool,'run',fail_stop)
    with pytest.raises(TimeoutError):profile_tool.apply(profile,tmp_path,'a'*40,tmp_path,0)
    assert calls[-1]==('systemctl','start','fdmr-gefs-collect.timer')


def test_unexpected_populated_parent_blocks_shrink(tmp_path,monkeypatch):
    monkeypatch.setattr(profile_tool,'workers',lambda:[])
    monkeypatch.setattr(profile_tool,'show',lambda unit:dict(LoadState='loaded',TasksCurrent='1' if unit=='fdmr.slice' else '0'))
    with pytest.raises(ValueError,match='unexpected child'):
        profile_tool.quiescent(tmp_path,require_empty_parent=True)
