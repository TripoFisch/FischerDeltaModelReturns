"""Read-only inspection of installed system service; no provider or capture call."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

REMOTE = r'''
from datetime import datetime,timezone
import hashlib,json,os,pwd,grp,socket,subprocess
from pathlib import Path
root=Path('/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2')
source=root/'source-0947a50229c36e3c7305c8599eb53cc81212a7bb/tools/validation/salinity_live_verification'
frozen=Path('/srv/fdmr-compute/research/salinity-contest-20261206v')
def command(args):
    p=subprocess.run(args,capture_output=True,text=True,timeout=20)
    assert len(p.stdout.encode())<1000000
    return {'command':args,'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stat(p):
    s=p.stat();return {'path':str(p),'mode':oct(s.st_mode&0o777),'owner':pwd.getpwuid(s.st_uid).pw_name,'group':grp.getgrgid(s.st_gid).gr_name,'bytes':s.st_size}
plan=json.loads((source/'plan.json').read_bytes())
paths={'prediction_sha256':frozen/'prospective-results-s5/retrospective.npz','forecast_receipt_sha256':frozen/'prospective-results-s5/prospective-receipt.json','baseline_sha256':frozen/'baseline-primary-s6/baselines.npz','baseline_receipt_sha256':frozen/'baseline-primary-s6/receipt.json','methods_sha256':frozen/'methods.py'}
hashes={key:{'actual':digest(path),'expected':plan[key],'matches':digest(path)==plan[key],'stat':stat(path)} for key,path in paths.items()}
assert all(r['matches'] for r in hashes.values())
props=['ActiveState','SubState','Result','ExecMainStatus','ExecMainStartTimestamp','ExecMainExitTimestamp','User','Group','Slice','CPUQuotaPerSecUSec','MemoryMax','MemorySwapMax','TimeoutStartUSec','ProtectSystem','ReadWritePaths','NoNewPrivileges','PrivateTmp','ExecStart','FragmentPath']
service=command(['systemctl','show','fdmr-salinity-verification.service',*[arg for p in props for arg in ['-p',p]]])
timer=command(['systemctl','show','fdmr-salinity-verification.timer','-p','ActiveState','-p','NextElapseUSecRealtime','-p','LastTriggerUSec','-p','Persistent','-p','UnitFileState','-p','FragmentPath'])
unit_text=command(['systemctl','cat','fdmr-salinity-verification.service','fdmr-salinity-verification.timer'])
journal=command(['journalctl','-u','fdmr-salinity-verification.service','--since','2026-12-06 04:20:00 UTC','--no-pager','-o','short-iso'])
completed=[];failures=[];incomplete=[]
for folder in sorted((root/'captures').glob('2026*')):
    if not folder.is_dir():continue
    final=folder/'complete.json'
    attempt=None
    if final.exists():
        record=json.loads(final.read_bytes());attempt=record['attempt']
        valid=all(digest(folder/attempt/name)==value for name,value in record['manifest'].items())
        assert valid
        completed.append({'capture':folder.name,'complete_sha256':digest(final),'manifest_valid':valid,'attempt':attempt,
                          'identity':record['identity'],'received_at':record['summary']['received_at'],'cutoff':record['summary']['cutoff']})
    for item in sorted(folder.glob('attempt-*')):
        if (item/'failure.json').exists():failures.append({'capture':folder.name,'attempt':item.name,'failure':json.loads((item/'failure.json').read_bytes())})
        elif item.name!=attempt:incomplete.append({'capture':folder.name,'attempt':item.name,'files':sorted(p.name for p in item.iterdir())})
fs=os.statvfs(root)
result={'schema':1,'inspected_at':datetime.now(timezone.utc).isoformat(),'hostname':socket.gethostname(),
        'system_manager_pid1':Path('/proc/1/comm').read_text().strip(),'uptime_seconds':float(Path('/proc/uptime').read_text().split()[0]),
        'service':service,'timer':timer,'unit_text':unit_text,'journal':journal,
        'enabled_timer_symlink':str((Path('/etc/systemd/system/timers.target.wants/fdmr-salinity-verification.timer')).resolve()),
        'source':{'verify_sha256':digest(source/'verify.py'),'plan_sha256':digest(source/'plan.json'),'verify_stat':stat(source/'verify.py'),'captures_stat':stat(root/'captures')},
        'frozen_inputs':hashes,'plan_times':{key:plan[key] for key in ['origin','forecast_end','stop_after','provider_delay_hours']},
        'completed_captures':completed,'failure_receipts':failures,'incomplete_attempts':incomplete,
        'capture_tree_bytes':sum(p.stat().st_size for p in (root/'captures').rglob('*') if p.is_file()),
        'filesystem_available_bytes':fs.f_bavail*fs.f_frsize}
print(json.dumps(result))
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    started = datetime.now(timezone.utc).isoformat()
    result = subprocess.run(["ssh", "bay-model", "python3 -"], input=REMOTE.encode(), capture_output=True, timeout=90, check=True)
    data = json.loads(result.stdout)
    data.update(local_received_at=datetime.now(timezone.utc).isoformat(), inspection_started_at=started,
                inspector_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                mutations=[], provider_requests=0, capture_invocations=0)
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"hostname": data["hostname"], "inspected_at": data["inspected_at"],
                      "timer": data["timer"]["stdout"], "service": data["service"]["stdout"],
                      "captures": [c["capture"] for c in data["completed_captures"]],
                      "failure_receipts": data["failure_receipts"], "incomplete_attempts": data["incomplete_attempts"],
                      "all_frozen_hashes_match": all(r["matches"] for r in data["frozen_inputs"].values()),
                      "capture_tree_bytes": data["capture_tree_bytes"], "filesystem_available_bytes": data["filesystem_available_bytes"]}, indent=2))


if __name__ == "__main__":
    main()
