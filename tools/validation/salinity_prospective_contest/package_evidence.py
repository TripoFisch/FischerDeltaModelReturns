"""Compact public scoring reproduction; large physical inputs stay on compute."""
import hashlib
import json
from pathlib import Path
import tarfile

HERE=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    members=[p for p in (HERE/'evidence').rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    members += list(HERE.glob('*.py'))+[p for p in HERE.glob('*.json') if p.name!='evidence-manifest.json']+[HERE/'README.md',HERE/'RESULTS.md']
    test=HERE.parents[2]/'python/tests/test_salinity_prospective_contest.py'
    archive=HERE/'evidence.tar.gz'
    with tarfile.open(archive,'w:gz',compresslevel=9) as tar:
        for p in sorted(set(members)):tar.add(p,arcname=p.relative_to(HERE).as_posix())
        tar.add(test,arcname='tests/test_salinity_prospective_contest.py')
    files=[p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='evidence-manifest.json']
    if any(p.stat().st_size>=8000000 for p in files):raise ValueError('public file exceeds8MB')
    manifest={'schema':1,'public_file_limit_bytes':8000000,'files':{p.relative_to(HERE).as_posix():{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(files)},'archive_members':{p.relative_to(HERE).as_posix():sha(p) for p in sorted(set(members))},'test_sha256':sha(test),'large_input_archive':'owned bay-model:/srv/fdmr-compute/research/salinity-contest-20261206v/salinity-operational-inputs-private.tar; outside Git and public evidence','scope':'All scores, masks, predictions, source-selected observations, native raw responses and actual capture receipts are public. Full HDF5/DSS source closures stay hash-bound on compute; public archive reproduces scoring and causal source decisions, not standalone physical re-execution.'}
    (HERE/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'public_files':len(files)+1,'archive_bytes':archive.stat().st_size,'largest_file_bytes':max(p.stat().st_size for p in files)}))

if __name__=='__main__':main()
