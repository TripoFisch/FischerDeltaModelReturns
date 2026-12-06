"""Read-only, hash-validated copy of named completed scheduled captures via SSH.

No provider requests, capture invocation or remote writes. Every export member
must be a regular nonsymlink file inside the exact installed experiment root.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile

HERE = Path(__file__).resolve().parent
PROTOCOL_SHA = "e743f05221f03d7084c4801097059bf0dbdf8b83eeff43869ad3451ab0a22511"
REMOTE = r'''
import hashlib,io,json,stat,sys,tarfile
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path('/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2')
SOURCE=ROOT/'source-0947a50229c36e3c7305c8599eb53cc81212a7bb/tools/validation/salinity_live_verification'
ALLOWED={'normalized.json','original_store_capture.json','raw.json','receipt.json','request.json','revisions.json','summary.json','supplemental_preorigin_primary_s6.json','support.npz'}
def checked(path):
    assert path.is_relative_to(ROOT)
    assert all(not p.is_symlink() for p in [path,*path.parents] if p==ROOT or p.is_relative_to(ROOT))
    assert stat.S_ISREG(path.stat().st_mode)
    data=path.read_bytes()
    assert len(data)<7000000
    return data
files={}
captures=[]
for hour in HOURS:
    assert hour in ['12','13']
    name='20261206T'+hour
    folder=ROOT/'captures'/name
    path=folder/'complete.json'
    if not path.exists():
        captures.append({'capture':name,'status':'unavailable','reason':'no complete.json at snapshot time'})
        continue
    raw=checked(path);complete=json.loads(raw)
    assert set(complete['manifest'])==ALLOWED
    attempt=complete['attempt'];assert attempt.startswith('attempt-') and '/' not in attempt and '\\' not in attempt
    files['inputs/'+name+'/complete.json']=(path,raw)
    for member,digest in complete['manifest'].items():
        path=folder/attempt/member;data=checked(path)
        assert hashlib.sha256(data).hexdigest()==digest, str(path)
        files['inputs/'+name+'/'+attempt+'/'+member]=(path,data)
    captures.append({'capture':name,'status':'complete','attempt':attempt,'complete_sha256':hashlib.sha256(raw).hexdigest(),'identity':complete['identity'],'cutoff':complete['summary']['cutoff'],'received_at':complete['summary']['received_at']})
for dest,path in [('inputs/deployment.json',ROOT/'deployment.json'),('installed-source/verify.py.txt',SOURCE/'verify.py'),('installed-source/plan.json',SOURCE/'plan.json'),('installed-source/service.txt',ROOT/'fdmr-salinity-verification.service'),('installed-source/timer.txt',ROOT/'fdmr-salinity-verification.timer')]:
    files[dest]=(path,checked(path))
assert sum(len(data) for _,data in files.values())<20000000
inventory={'schema':1,'snapshot_at':datetime.now(timezone.utc).isoformat(),'host':'bay-model','root':str(ROOT),'captures':captures,'files':{name:{'source':str(path),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()} for name,(path,data) in sorted(files.items())}}
if EXPECTED is None:
    print(json.dumps(inventory))
else:
    assert inventory['files']==EXPECTED['files'],'source changed between inventory and export'
    assert inventory['captures']==EXPECTED['captures'],'completion changed between inventory and export'
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode='w:gz') as archive:
        for name,(_,data) in sorted(files.items()):
            member=tarfile.TarInfo(name);member.size=len(data);member.mode=0o444;member.mtime=0
            archive.addfile(member,io.BytesIO(data))
    assert out.tell()<8000000
    sys.stdout.buffer.write(out.getvalue())
'''


def remote(hours, expected=None):
    code = "HOURS=" + repr(hours) + "\nEXPECTED=" + repr(expected) + "\n" + REMOTE
    result = subprocess.run(["ssh", "bay-model", "python3 -"], input=code.encode(), capture_output=True, timeout=90)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace"))
    if len(result.stdout) >= 8_000_000:
        raise ValueError("snapshot response exceeds bound")
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", nargs="+", required=True, choices=["12", "13"])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assert hashlib.sha256((HERE / "protocol.json").read_bytes()).hexdigest() == PROTOCOL_SHA
    args.out.mkdir(parents=True, exist_ok=False)
    started = datetime.now(timezone.utc).isoformat()
    raw = remote(args.hours)
    (args.out / "inventory.json").write_bytes(raw)
    inventory = json.loads(raw)
    archive = remote(args.hours, inventory)
    (args.out / "snapshot.tar.gz").write_bytes(archive)
    with tarfile.open(fileobj=io.BytesIO(archive)) as source:
        members = source.getmembers()
        assert {m.name for m in members} == set(inventory["files"])
        for member in members:
            assert member.isfile() and not member.name.startswith("/") and ".." not in Path(member.name).parts
            data = source.extractfile(member).read()
            expected = inventory["files"][member.name]
            assert len(data) == expected["bytes"] and hashlib.sha256(data).hexdigest() == expected["sha256"]
            target = args.out / "retained" / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(data)
    receipt = dict(started_at=started, completed_at=datetime.now(timezone.utc).isoformat(),
                   protocol_sha256=PROTOCOL_SHA, snapshot_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   inventory_sha256=hashlib.sha256(raw).hexdigest(), archive_sha256=hashlib.sha256(archive).hexdigest(),
                   archive_bytes=len(archive), files=len(inventory["files"]),
                   captures=[dict(capture=c["capture"], status=c["status"], complete_sha256=c.get("complete_sha256")) for c in inventory["captures"]])
    (args.out / "snapshot-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
