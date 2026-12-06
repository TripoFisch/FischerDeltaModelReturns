from pathlib import Path
import subprocess

here=Path(__file__).resolve().parent
remote='/srv/fdmr-compute/research/gate-transport-controls-20261206a'
for name in ['build.sh','refactor_replay.py']:
    subprocess.run(['scp',str(here/name),'bay-model:'+remote+'/'+name],check=True)
command=('systemd-run --unit=fdmr-gate-transport-controls-a --wait --pipe --service-type=oneshot '
         '-p User=fdmr -p Group=fdmr -p Slice=fdmr-research-hour.slice -p CPUQuota=200% '
         '-p MemoryMax=6G -p MemorySwapMax=0 -p TimeoutStartSec=1800 '
         '/bin/bash '+remote+'/build.sh')
with (here/'compute.stdout').open('wb') as out,(here/'compute.stderr').open('wb') as err:
    result=subprocess.run(['ssh','bay-model',command],stdout=out,stderr=err)
print('Compute job exit:',result.returncode)
result.check_returncode()
