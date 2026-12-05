"""Archive complete scoring evidence and frozen carrier inputs with manifests."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile


def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def archive(root,out,paths):
    manifest=[]
    with tarfile.open(out,'w:gz') as t:
        for p in sorted(set(paths)):
            if not p.is_file():continue
            name=str(p.relative_to(root));t.add(p,arcname=name,recursive=False)
            manifest.append({'path':name,'bytes':p.stat().st_size,'sha256':sha(p)})
    return {'path':str(out),'bytes':out.stat().st_size,'sha256':sha(out),'members':manifest}


def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();root=a.root
    units=['parity-g1','parity-g2','build-g1','build-g2','build-g3','replays-g1','replays-g2','nativeprobe-build-g1','nativeprobe-g1','geometrymetrics-g1','geometrymetrics-g2','geometrymetrics-g3','score-g1','score-g2']
    props=['ExecMainStatus','ExecMainStartTimestamp','ExecMainExitTimestamp','CPUUsageNSec','MemoryPeak','MemoryMax','CPUQuotaPerSecUSec','TimeoutStartUSec','Result']
    resources={}
    for unit in units:
        data=subprocess.check_output(['systemctl','show','fdmr-nearshore-'+unit,*['--property='+x for x in props]],text=True)
        resources[unit]=dict(line.split('=',1) for line in data.splitlines() if '=' in line)
    (root/'results/execution-receipt.json').write_text(json.dumps({'collected_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'units':resources,
        'policy':'Parent paused worker only during parallel replay; restored afterward; GEFS active. Research slice24cores56GiB. Replayunit24CPUs32GiB, otherjobs1CPU. No production installation or deployment in experiment.',
        'failures_retained':['parity-g1 NumPy timestamp JSON serialization; corrected without physics change','build-g2 parity function shadowed by local dict; corrected without physics change','geometrymetrics-g1 missing Shapely in base environment; used existing isolated research venv','specs-g1 incorrect retained filename and specs-g3 dependent build failure; both preserved.']},indent=2)+'\n')
    base=[root/'plan.json',root/'control-amendment.json',root/'prototype.json',root/'prototype-ownership.npz',
          root/'specs-g2/receipt.json',root/'specs-g4/receipt.json',root/'results/parity-g2/parity.json',
          root/'results/branches-g3/build-receipt.json',root/'results/geometry-metrics-common.json',root/'results/execution-receipt.json',root/'results/scored-g2/results.json']
    base.extend(root.glob('*.py'))
    base.extend((root/'results/native-probes').glob('*.json'))
    for run in ['replays-g1','replays-g2']:
        base.extend((root/'results'/run).glob('*.jsonl'));base.append(root/'results'/run/'execution.json')
    for branch in ['archived','reconstructed','repaired']:
        base.extend((root/'results/branches-g3'/branch/'geometry').glob('*.json'))
    scoring=archive(root,root/'scoring-bundle.tar.gz',base)
    carrier=[]
    for branch in ['archived','reconstructed','repaired']:
        for reach in ['bay','coast']:
            carrier.extend((root/'results/branches-g3'/branch/reach).glob('*.fdf'))
    carrier.extend((root/'additional').rglob('*manifest.json'))
    carrier_receipt=archive(root,root/'carrier-bundle.tar.gz',carrier)
    receipt={'scoring':scoring,'carrier':carrier_receipt,
             'additional_sources':{'sha256':sha(root/'additional-sources.tar.gz'),'bytes':(root/'additional-sources.tar.gz').stat().st_size},
             'scope':'Scoring bundle contains every256 raw trajectory output plus source scripts, geometry and receipts. Carrier bundle contains actual controlled Bay/coast core fields. Original source caches are separately hash-retained; prior regional snapshot holds unchanged network forcings.'}
    (root/'archive-manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:{z:v[z] for z in ['bytes','sha256']} for k,v in receipt.items() if isinstance(v,dict)}))


if __name__=='__main__':main()
