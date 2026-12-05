"""Inspect or install the main-verified shared Bay resource profile.

Default is read-only. Apply never stops a worker or a research job: drain and
stop queue workers first. The GEFS timer is paused only while its current
collection finishes, and its prior active state is restored even on failure.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
GIB = 1024**3
PROFILE = Path(__file__).with_name('resource-profile.json')
RECEIPT = Path('/var/lib/fdmr/resource-profile/applied.json')
THREAD_VARIABLES = {'OMP_NUM_THREADS','OMP_THREAD_LIMIT','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
                    'NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'}


def validate(profile):
    parent, groups = profile['parent'], profile['groups']
    if profile['version'] != 1 or set(groups) != {'research', 'queue', 'weather'}:
        raise ValueError('Unsupported resource profile')
    if parent['unit'] != 'fdmr.slice' or any(groups[k]['unit'] != f'fdmr-{k}.slice' for k in groups):
        raise ValueError('Resource unit names are fixed')
    positive = lambda v: type(v) in (int,float) and math.isfinite(v) and v>0  # noqa: E731
    if not all(positive(profile[k]) for k in ['container_memory_gib','container_reserve_gib']):
        raise ValueError('Invalid container memory budget')
    for item in [parent, *groups.values()]:
        if (not all(positive(item[k]) for k in ['cpus','memory_high_gib','memory_max_gib'])
                or item['memory_high_gib'] > item['memory_max_gib']):
            raise ValueError('Invalid CPU or memory limits')
    if sum(v['memory_max_gib'] for v in groups.values()) > parent['memory_max_gib']:
        raise ValueError('Child memory ceilings exceed the common parent')
    if sum(v['cpus'] for v in groups.values()) > parent['cpus']:
        raise ValueError('Child CPU ceilings exceed the common parent')
    if parent['memory_max_gib']+profile['container_reserve_gib'] > profile['container_memory_gib']:
        raise ValueError('No container/OS memory reserve')
    if (set(profile['numerical_threads']) != THREAD_VARIABLES
            or any(type(v) is not int or v != 1 for v in profile['numerical_threads'].values())):
        raise ValueError('Nested numerical threads must remain one')
    if (any(type(g['max_workers']) is not int or not 1<=g['max_workers']<=g['cpus'] for g in groups.values())
            or groups['queue']['max_workers'] != 1 or groups['weather']['max_workers'] != 1):
        raise ValueError('Invalid process concurrency')
    return profile


def job_budget(profile, cpus, memory_gib, workers, occupied_cpus=0., occupied_memory_gib=0.):
    """Admission arithmetic, in addition to enforced aggregate cgroup limits."""
    budget = profile['groups']['research']
    if (any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in [cpus,memory_gib,occupied_cpus,occupied_memory_gib])
            or type(workers) is not int or not 0 < cpus <= budget['cpus'] or not 0 < memory_gib <= budget['memory_max_gib']
            or not 1 <= workers <= min(cpus, budget['max_workers'])):
        raise ValueError('Job exceeds the research CPU, memory or worker budget')
    if occupied_cpus+cpus > budget['cpus'] or occupied_memory_gib+memory_gib > budget['memory_max_gib']:
        raise ValueError('Concurrent declared job ceilings exceed the research budget')
    return {'cpus': cpus, 'memory_gib': memory_gib, 'workers': workers}


def render(profile):
    validate(profile)
    files = {}
    groups = [profile['parent'], *profile['groups'].values()]
    # Retain the historical research launch slice with the SAME durable cap;
    # the research parent also covers any new child slice.
    groups.append({**profile['groups']['research'], 'unit': 'fdmr-research-hour.slice'})
    for item in groups:
        files['/etc/systemd/system/'+item['unit']] = (
            '# Managed by runner/compute/resource_profile.py; source is verified on main.\n'
            '[Unit]\nDescription=FDMR shared-host resource budget\n\n[Slice]\n'
            f"CPUQuota={item['cpus']*100:g}%\nMemoryHigh={int(item['memory_high_gib']*GIB)}\n"
            f"MemoryMax={int(item['memory_max_gib']*GIB)}\nMemorySwapMax=0\n")
    env = ''.join(f'Environment={k}={v}\n' for k,v in profile['numerical_threads'].items())
    for service, group in [('fdmr-compute@.service', 'queue'), ('fdmr-gefs-collect.service', 'weather')]:
        item = profile['groups'][group]
        files[f'/etc/systemd/system/{service}.d/50-shared-resources.conf'] = (
            '# Managed shared-host placement; base isolation settings remain unchanged.\n[Service]\n'
            f"Slice={item['unit']}\nCPUQuota={item['cpus']*100:g}%\n"
            f"MemoryHigh={int(item['memory_high_gib']*GIB)}\nMemoryMax={int(item['memory_max_gib']*GIB)}\n"
            'MemorySwapMax=0\n'+env)
    files['/etc/fdmr-research.env'] = ''.join(f'{k}={v}\n' for k,v in profile['numerical_threads'].items())
    return files


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=60).stdout


def show(unit):
    text = run('systemctl', 'show', unit, '--no-pager', '-p', 'Id,LoadState,ActiveState,SubState,MainPID,TasksCurrent,ControlGroup,CPUQuotaPerSecUSec,MemoryHigh,MemoryMax,MemorySwapMax')
    return dict(line.split('=',1) for line in text.splitlines() if '=' in line)


def live_research(state):
    """Retained active(exited) experiment units are not running workloads."""
    value = state.get('TasksCurrent', '')
    return value.isdigit() and int(value)>0


def workers():
    text = run('systemctl', 'list-units', 'fdmr-compute@*.service', '--all', '--plain', '--no-legend', '--no-pager')
    return [show(line.split()[0]) for line in text.splitlines() if line.strip()]


def quiescent(queue, require_empty_parent=False):
    if any(s.get('ActiveState') in {'active','activating','deactivating','reloading'} for s in workers()):
        raise ValueError('Drain and stop queue workers before applying the profile; no worker is stopped automatically')
    for path in (queue/'jobs').glob('*/status.json'):
        if json.loads(path.read_text()).get('status') in {'queued','running'}:
            raise ValueError('Queue has queued/running work; stop submissions and drain it first')
    for unit in ['fdmr-research.slice', 'fdmr-research-hour.slice']:
        if live_research(show(unit)):
            raise ValueError('Research processes are still running; wait for them to finish')
    if require_empty_parent:
        state = show('fdmr.slice')
        if live_research(state) or (state.get('LoadState')=='loaded' and not state.get('TasksCurrent','').isdigit()):
            raise ValueError('Common Bay workload parent is not verifiably empty; do not shrink an unexpected child workload')


def verify_main(root, commit):
    if Path(__file__).resolve() != (root/'runner/compute/resource_profile.py').resolve():
        raise ValueError('Installer must execute from the same complete source tree being verified')
    path = root/'runner/require_main.py'
    spec = importlib.util.spec_from_file_location('fdmr_resource_main_guard',path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module.verify_source(root,commit)


def seconds(value):
    match = re.fullmatch(r'([0-9.]+)(us|ms|s)',value)
    if not match:
        raise ValueError('Unbounded or unexpected CPU quota: '+value)
    return float(match[1])*{'us':1e-6,'ms':1e-3,'s':1}[match[2]]


def effective(profile):
    actual = {}
    for item in [profile['parent'], *profile['groups'].values()]:
        state = show(item['unit'])
        if (int(state['MemoryMax']) != int(item['memory_max_gib']*GIB)
                or int(state['MemoryHigh']) != int(item['memory_high_gib']*GIB)
                or int(state['MemorySwapMax']) != 0
                or abs(seconds(state['CPUQuotaPerSecUSec'])-item['cpus'])>1e-9):
            raise ValueError('Effective systemd settings differ from profile: '+item['unit'])
        actual[item['unit']] = state
    return actual


def anonymous_memory():
    stat = dict(line.split() for line in Path('/sys/fs/cgroup/memory.stat').read_text().splitlines())
    return int(stat.get('anon',0))+int(stat.get('shmem',0))


def apply(profile, root, commit, queue, wait_seconds):
    if root.resolve()!=ROOT or not isinstance(commit,str) or not re.fullmatch('[0-9a-f]{40}',commit):
        raise ValueError('Apply requires this exact source root and an explicit full lowercase main commit SHA')
    if os.name != 'posix' or os.geteuid()!=0:
        raise ValueError('Apply requires root inside the Bay compute container')
    verification = verify_main(root,commit)
    quiescent(queue)
    # Anonymous pages cannot be reclaimed like file cache. Refuse a lower
    # aggregate ceiling when the container's actual anonymous footprint alone
    # already exceeds it. Host-side controller separately checks CT headroom.
    if anonymous_memory() >= profile['parent']['memory_max_gib']*GIB:
        raise ValueError('Anonymous/shared memory exceeds the proposed parent cap')
    timer = 'fdmr-gefs-collect.timer'
    restore_timer = show(timer).get('ActiveState') == 'active'
    try:
        run('systemctl','stop',timer)
        deadline = time.monotonic()+wait_seconds
        while show('fdmr-gefs-collect.service').get('ActiveState') in {'active','activating','deactivating','reloading'}:
            if time.monotonic()>=deadline:
                raise TimeoutError('GEFS is still collecting; timer will be restored, collector is not killed')
            time.sleep(min(2,max(0,deadline-time.monotonic())))
        quiescent(queue,require_empty_parent=True)
        files = render(profile)
        backup = RECEIPT.parent/'backups'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        hashes = {}
        for name,content in files.items():
            path = Path(name)
            if path.is_symlink():
                raise ValueError('Refusing to replace resource configuration symlink: '+name)
            if path.exists():
                saved = backup/path.relative_to('/')
                saved.parent.mkdir(parents=True,exist_ok=True); saved.write_bytes(path.read_bytes())
            path.parent.mkdir(parents=True,exist_ok=True)
            temporary = path.with_name(path.name+'.fdmr-new')
            temporary.write_text(content,encoding='utf-8'); temporary.chmod(0o644); temporary.replace(path)
            hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        slices = [name for name in files if name.endswith('.slice')]
        run('systemd-analyze','verify',*slices)
        run('systemctl','daemon-reload')
        run('systemctl','start',*[Path(name).name for name in slices])
        # Earlier experiments installed a transient56GiB/24CPU child override.
        # Clamp that override as well; persistent unit files govern after reboot.
        item = profile['groups']['research']
        run('systemctl','set-property','--runtime','fdmr-research-hour.slice',
            f"CPUQuota={item['cpus']*100:g}%",f"MemoryHigh={int(item['memory_high_gib']*GIB)}",
            f"MemoryMax={int(item['memory_max_gib']*GIB)}",'MemorySwapMax=0')
        state = effective(profile)
        result = {'applied_at':datetime.now(timezone.utc).isoformat(),'main_verification':verification,
                  'profile':profile,'profile_sha256':hashlib.sha256(PROFILE.read_bytes()).hexdigest(),
                  'installed_sha256':hashes,'effective':state,'backup':str(backup),
                  'queue_workers_restarted':False,'gefs_timer_restore_requested':restore_timer}
        RECEIPT.parent.mkdir(parents=True,exist_ok=True)
        RECEIPT.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        return result
    finally:
        if restore_timer:
            run('systemctl','start',timer)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--apply',action='store_true',help='install only after verifying all source belongs to main')
    ap.add_argument('--commit',help='exact source commit already on GitHub main; required for apply')
    ap.add_argument('--root',type=Path,default=ROOT)
    ap.add_argument('--queue',type=Path,default=Path('/srv/fdmr-compute'))
    ap.add_argument('--wait-seconds',type=int,default=1800)
    args=ap.parse_args()
    if not 0<=args.wait_seconds<=3600: ap.error('wait-seconds must be0..3600')
    profile=validate(json.loads(PROFILE.read_text()))
    if args.apply:
        result=apply(profile,args.root.resolve(),args.commit,args.queue,args.wait_seconds)
    else:
        result={'dry_run':True,'profile':profile,'files':render(profile),
                'procedure':'Stop new submissions; drain and stop queue workers; wait for research; apply pauses GEFS timer and waits without killing collector; host budget change follows; restart worker@1 and retain GEFS timer.'}
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
