"""Hash the compact public study and create one bounded downloadable bundle."""
import hashlib
import json
import tarfile
from pathlib import Path


def run(base):
    evidence=base/'evidence'
    excluded={'manifest.json','delivery-manifest.json','gate-adcp-evidence.tar.gz','reproduction.json'}
    files=[]
    for path in sorted(base.rglob('*')):
        if not path.is_file() or any(p in ('__pycache__','.pytest_cache','.ruff_cache') for p in path.parts) or path.name in excluded:continue
        payload=path.read_bytes()
        if len(payload)>=8_000_000:raise ValueError('public artifact too large: '+str(path))
        files.append({'file':path.relative_to(base).as_posix(),'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
    manifest={'schema':1,'scope':'Complete compact study payloads; original large ZIP/native files remain separately retained by source receipt. Bundle checksum is in delivery-manifest.json.','files':files}
    (evidence/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    archive=evidence/'gate-adcp-evidence.tar.gz'
    with tarfile.open(archive,'w:gz') as out:
        for row in files:out.add(base/row['file'],arcname='gate_adcp_benchmark/'+row['file'])
        out.add(evidence/'manifest.json',arcname='gate_adcp_benchmark/evidence/manifest.json')
    payload=archive.read_bytes()
    if len(payload)>=8_000_000:raise ValueError('bundle exceeds publication bound')
    receipt={'file':archive.name,'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest(),'payload_files':len(files),'extraction_directory':'gate_adcp_benchmark'}
    (evidence/'delivery-manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':run(Path(__file__).resolve().parent)
