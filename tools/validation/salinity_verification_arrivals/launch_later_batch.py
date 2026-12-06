"""Run only a prepared predeclared T09/T10/T11 read-only audit batch on compute."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    args = parser.parse_args()
    assert datetime.now(timezone.utc) < datetime(2026, 12, 6, 11, 45, tzinfo=timezone.utc)
    meta = json.loads((args.bundle / "batch-meta.json").read_bytes())
    batch = meta["batch"]
    assert batch in ("t09", "t10", "t11")
    archive = args.bundle / "source.tar.gz"
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == meta["archive_sha256"]
    remote = "/srv/fdmr-compute/research/salinity-arrivals-20261206-" + batch
    init = "from pathlib import Path\np=Path(" + repr(remote) + ")\np.mkdir(exist_ok=False)\n"
    subprocess.run(["ssh", "bay-model", "python3 -"], input=init.encode(), check=True)
    subprocess.run(["scp", str(archive), "bay-model:" + remote + "/source.tar.gz"], check=True)
    code = r'''
import hashlib,os,pwd,subprocess,tarfile
from pathlib import Path
root=Path(ROOT)
assert root.parent==Path('/srv/fdmr-compute/research')
archive=root/'source.tar.gz'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==META['archive_sha256']
with tarfile.open(archive) as source:
    for member in source.getmembers():
        assert member.isfile() and not member.name.startswith('/') and '..' not in Path(member.name).parts
        target=root/member.name
        assert target.is_relative_to(root)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as stream:stream.write(source.extractfile(member).read())
        target.chmod(0o444)
account=pwd.getpwnam('fdmr')
out=root/'results';out.mkdir(mode=0o750);os.chown(out,account.pw_uid,account.pw_gid)
package=root/'tools/validation/salinity_verification_arrivals'
subprocess.run(['systemd-run','--unit=fdmr-salinity-arrivals-'+META['batch']+'-20261206','--wait','--collect',
 '--uid=fdmr','--gid=fdmr','--property=Slice=fdmr-research-hour.slice','--property=CPUQuota=100%',
 '--property=MemoryMax=2G','--property=MemorySwapMax=0','--property=RuntimeMaxSec=1800',
 '--property=EnvironmentFile=/etc/fdmr-research.env','--setenv=OPENBLAS_NUM_THREADS=1',
 '--setenv=OMP_NUM_THREADS=1','--setenv=MKL_NUM_THREADS=1','--setenv=NUMEXPR_NUM_THREADS=1',
 '/home/fdmr/venv/bin/python',str(package/'run_batch.py'),'--root',str(package),
 '--frozen','/srv/fdmr-compute/research/salinity-contest-20261206v','--freeze',str(package/META['freeze']),
 '--out',str(out/('batch-'+META['batch']))],check=True)
'''
    subprocess.run(["ssh", "bay-model", "python3 -"], input=("ROOT=" + repr(remote) + "\nMETA=" + repr(meta) + "\n" + code).encode(), check=True)


if __name__ == "__main__":
    main()
