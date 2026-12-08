"""Run one fresh bounded audit on the authorized compute host; never fetch observations."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

from followup_common import read, sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--run-id', default='a')
    args = parser.parse_args()
    if not re.fullmatch('[a-z0-9]{1,12}', args.run_id):
        raise ValueError('invalid run id')
    meta = read(args.prepared / 'stage-receipt.json')
    archive = args.prepared / 'source.tar.gz'
    if sha(archive) != meta['archive_sha256'] or archive.stat().st_size != meta['archive_bytes']:
        raise ValueError('prepared archive changed')
    if meta['limits'] != {'cpu': 1, 'memory_gib': 3, 'swap_bytes': 0, 'threads': 1, 'slice': 'fdmr-research-hour.slice', 'wall_seconds': 1800}:
        raise ValueError('unexpected assigned resources')
    remote = '/srv/fdmr-compute/research/salinity-followup-20261206-' + args.run_id
    unit = 'fdmr-salinity-followup-20261206-' + args.run_id
    args.out.mkdir(parents=True, exist_ok=False)
    init = 'from pathlib import Path\np=Path(' + repr(remote) + ')\np.mkdir(exist_ok=False)\n'
    subprocess.run(['ssh', 'bay-model', 'python3 -'], input=init.encode(), check=True, timeout=30)
    subprocess.run(['scp', str(archive), 'bay-model:' + remote + '/source.tar.gz'], check=True, timeout=60)
    code = r'''
import hashlib,os,pwd,subprocess,tarfile
from pathlib import Path
root=Path(ROOT)
assert root.parent==Path('/srv/fdmr-compute/research') and not root.is_symlink()
archive=root/'source.tar.gz'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==META['archive_sha256']
limits=subprocess.check_output(['systemctl','show','fdmr-research-hour.slice','-p','CPUQuotaPerSecUSec','-p','MemoryMax','-p','MemorySwapMax','-p','TasksCurrent'],text=True)
print(limits,flush=True)
props=dict(line.split('=',1) for line in limits.splitlines() if '=' in line)
assert props['CPUQuotaPerSecUSec']=='8s' and int(props['MemoryMax'])==22*1024**3 and props['MemorySwapMax']=='0'
with tarfile.open(archive) as source:
 members=source.getmembers()
 assert len({m.name for m in members})==len(members) and sum(m.size for m in members)<64000000
 for member in members:
  assert member.isfile() and member.size<8000000 and member.name.startswith('tools/validation/') and '..' not in Path(member.name).parts
  target=root/member.name
  assert target.is_relative_to(root)
  target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as stream:stream.write(source.extractfile(member).read())
  target.chmod(0o444)
account=pwd.getpwnam('fdmr');out=root/'results';out.mkdir(mode=0o750);os.chown(out,account.pw_uid,account.pw_gid)
package=root/'tools/validation/salinity_followup_20261206'
subprocess.run(['systemd-run','--unit='+UNIT,'--wait','--collect','--uid=fdmr','--gid=fdmr',
 '--property=Slice=fdmr-research-hour.slice','--property=CPUQuota=100%','--property=MemoryMax=3G',
 '--property=MemorySwapMax=0','--property=RuntimeMaxSec=1800','--property=EnvironmentFile=/etc/fdmr-research.env',
 '--setenv=OPENBLAS_NUM_THREADS=1','--setenv=OMP_NUM_THREADS=1','--setenv=MKL_NUM_THREADS=1','--setenv=NUMEXPR_NUM_THREADS=1',
 '/home/fdmr/venv/bin/python',str(package/'run.py'),'--root',str(package),'--out',str(out/'analysis')],check=True)
'''
    started = datetime.now(timezone.utc).isoformat()
    process = subprocess.run(['ssh', 'bay-model', 'python3 -'], input=('ROOT=' + repr(remote) + '\nUNIT=' + repr(unit) + '\nMETA=' + repr(meta) + '\n' + code).encode(), capture_output=True, timeout=1900)
    for name in ('stdout', 'stderr'):
        (args.out / ('launch-' + name + '.txt')).write_bytes(getattr(process, name))
    receipt = {'schema': 1, 'started_at_utc': started, 'finished_at_utc': datetime.now(timezone.utc).isoformat(),
               'returncode': process.returncode, 'remote_root': remote, 'unit': unit,
               'source_archive_sha256': meta['archive_sha256'], 'freeze_sha256': meta['freeze_sha256'],
               'launcher_sha256': sha(Path(__file__)), 'limits': meta['limits'], 'provider_requests': 0}
    write(args.out / 'launch-receipt.json', receipt)
    journal = subprocess.run(['ssh', 'bay-model', 'journalctl -u ' + unit + ' --no-pager -o short-iso'], capture_output=True, timeout=30)
    (args.out / 'compute-journal.txt').write_bytes(journal.stdout)
    if process.returncode:
        print(json.dumps(receipt, indent=2))
        sys.exit(process.returncode)
    subprocess.run(['scp', '-r', 'bay-model:' + remote + '/results/analysis', str(args.out / 'results')], check=True, timeout=60)
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
