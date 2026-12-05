"""Execute the frozen128-case receipt, under an externally bounded slice."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('--specs',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--workers',type=int,default=4);a=p.parse_args()
    if not 1<=a.workers<=8:raise ValueError('Declared maximum8 research CPUs')
    receiptpath=a.specs/'receipt.json';receipt=json.loads(receiptpath.read_text());binary=Path(receipt['binary'])
    expected=receipt.get('expected_cases',128)
    if expected not in (24,128) or sha(binary)!=receipt['binary_sha256'] or len(receipt['cases'])!=expected:raise ValueError('Frozen execution identity differs')
    for c in receipt['cases']:
        if sha(c['file'])!=c['sha256']:raise ValueError('Release spec changed before launch')
        for field in c['field_identity']:
            if sha(field['path'])!=field['sha256']:raise ValueError('Carrier field changed before launch')
    a.out.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ)
    for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS','BLIS_NUM_THREADS']:env[name]='1'
    def execute(case):
        output=a.out/(case['name']+'.jsonl');log=a.out/(case['name']+'.log');start=time.monotonic()
        command=[str(binary),case['file'],str(output)]
        with log.open('wb') as stream:
            try:
                done=subprocess.run(command,env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=1800)
                code=done.returncode;error=None
            except subprocess.TimeoutExpired:
                code=-1;error='Declared30-minute per-case timeout'
        result={'name':case['name'],'command':command,'exit_code':code,'error':error,'elapsed_s':time.monotonic()-start,
                'spec_sha256':sha(case['file']),'output_sha256':sha(output) if output.exists() else None,'log_sha256':sha(log)}
        print(json.dumps(result),flush=True);return result
    with ThreadPoolExecutor(max_workers=a.workers) as pool:results=list(pool.map(execute,receipt['cases']))
    result={'created_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'source_sha256':sha(__file__),
            'evaluation_mode':receipt['evaluation_mode'],'promotion_forbidden':receipt['promotion_forbidden'],'native_candidate_eligible':receipt['native_candidate_eligible'],
            'spec_receipt_sha256':sha(receiptpath),'binary_sha256':sha(binary),'workers':a.workers,
            'success':all(r['exit_code']==0 for r in results),'cases':results}
    (a.out/'execution.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    if not result['success']:raise SystemExit('One or more declared replays failed; no partial-cohort score')


if __name__=='__main__':main()
