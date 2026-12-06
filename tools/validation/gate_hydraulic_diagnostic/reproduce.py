"""Restore exact public evidence and rerun frozen independent NumPy audits.

The package is read-only. All reconstruction and new receipts go into a new
explicit output directory, or a fresh temporary directory.
"""
from __future__ import annotations
import argparse
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

HERE=Path(__file__).resolve().parent


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def extract(archive,destination):
    destination.mkdir(parents=True,exist_ok=False)
    with tarfile.open(archive,'r:*') as tf:
        for member in tf.getmembers():
            target=(destination/member.name).resolve()
            if not target.is_relative_to(destination.resolve()):
                raise ValueError(f'unsupported archive member {member.name}')
            if member.isdir():
                target.mkdir(parents=True,exist_ok=True)
                continue
            if not member.isfile():raise ValueError(f'unsupported archive member {member.name}')
            target.parent.mkdir(parents=True,exist_ok=True)
            with tf.extractfile(member) as source,target.open('xb') as output:
                while block:=source.read(1024*1024):output.write(block)


def comparable(actual,expected,path='root'):
    if isinstance(expected,dict):
        if actual.keys()!=expected.keys():raise AssertionError(path+' keys differ')
        for key in expected:comparable(actual[key],expected[key],path+'.'+key)
    elif isinstance(expected,list):
        if len(actual)!=len(expected):raise AssertionError(path+' length differs')
        for i,(a,b) in enumerate(zip(actual,expected)):comparable(a,b,path+f'[{i}]')
    elif isinstance(expected,float):
        if not isinstance(actual,(int,float)) or not math.isfinite(actual) or not math.isfinite(expected):
            raise AssertionError(path+' contains a nonfinite or nonnumeric result')
        if abs(actual-expected)>1e-10+1e-8*abs(expected):raise AssertionError(path+f': {actual} != {expected}')
    elif actual!=expected:raise AssertionError(path+f': {actual} != {expected}')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,help='new directory only')
    p.add_argument('--quick',action='store_true',help='verify all package/raw hashes without numerical rescoring')
    args=p.parse_args()
    out=args.output or Path(tempfile.mkdtemp(prefix='fdmr-hydraulic-audit-'))
    if args.output:out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((HERE/'manifest.json').read_text())
    for item in manifest['files']:
        path=HERE/item['path']
        if path.stat().st_size!=item['bytes'] or digest(path)!=item['sha256']:
            raise ValueError('package hash mismatch: '+item['path'])
    arc=json.loads((HERE/'evidence/archive.json').read_text())
    joined=out/'complete-evidence.tar.gz'
    with joined.open('xb') as stream:
        for part in arc['parts']:
            path=HERE/'evidence'/part['file']
            raw=gzip.decompress(path.read_bytes())
            if len(raw)!=part['raw_bytes'] or hashlib.sha256(raw).hexdigest()!=part['raw_sha256']:
                raise ValueError('fragment raw hash mismatch')
            stream.write(raw)
    if digest(joined)!=arc['archive_sha256']:raise ValueError('joined archive hash mismatch')
    payload=out/'payload';extract(joined,payload)
    for item in arc['members']:
        path=payload/item['path']
        if path.stat().st_size!=item['bytes'] or digest(path)!=item['sha256']:
            raise ValueError('restored raw hash mismatch: '+item['path'])
    report={'package_files':len(manifest['files']),'raw_files':len(arc['members']),
            'restore_hashes':'pass','output':str(out.resolve()),'numerical_audits':[]}
    if not args.quick:
        b=out/'source-b';e=out/'source-e'
        extract(payload/'sources/source-b.tar.gz',b);extract(payload/'sources/source-e.tar.gz',e)
        sb=b/'tools/validation/gate_hydraulic_diagnostic'
        se=e/'tools/validation/gate_hydraulic_diagnostic'
        jobs=[('score-b.json',sb/'score.py',[payload/'returned/results-b',payload/'inputs/fine-witness.npz'],['--isolated',payload/'returned/interface-control.csv']),
              ('modal-b.json',se/'modal_analysis.py',[payload/'returned/results-b',payload/'inputs/fine-witness.npz'],[]),
              ('trace-checks.json',se/'trace_checks.py',[payload/'returned/results-b'],[]),
              ('heldout-native-score-e.json',se/'heldout_score.py',[payload/'returned/heldout-native-e'],[]),
              ('heldout-coupled-score-e.json',se/'heldout_coupled_score.py',[payload/'returned/heldout-coupled-e',payload/'inputs/fine-witness.npz'],[])]
        for name,script,positional,extra in jobs:
            target=out/name
            env={**os.environ,**{key:'1' for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS')}}
            subprocess.run([sys.executable,str(script),*map(str,positional),str(target),*map(str,extra)],check=True,env=env)
            comparable(json.loads(target.read_text()),json.loads((payload/'returned'/name).read_text()))
            report['numerical_audits'].append({'receipt':name,'status':'pass'})
        summary=out/'result-summary.json'
        subprocess.run([sys.executable,str(HERE/'summarize_results.py'),str(payload),str(summary)],check=True,env=env)
        comparable(json.loads(summary.read_text()),json.loads((HERE/'evidence/result-summary.json').read_text()))
        report['numerical_audits'].append({'receipt':'result-summary.json','status':'pass'})
    (out/'reproduction-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
