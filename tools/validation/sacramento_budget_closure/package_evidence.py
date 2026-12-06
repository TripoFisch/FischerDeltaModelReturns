"""Create the compact public source package and record larger retained originals."""
import hashlib
import json
from pathlib import Path
import tarfile

HERE=Path(__file__).resolve().parent
evidence=HERE/'evidence'
archive=HERE/'source-evidence.tar.gz'
catalogue={'compute_root':'/srv/fdmr-compute/research/sacramento-budget-20261206u',
    'included':[],'retained_only_on_compute_and_private_local_evidence':[]}
with tarfile.open(archive,'w:gz') as tar:
    for folder in ('raw','raw-followup'):
        manifest=json.loads((evidence/folder/'manifest.json').read_text())
        tar.add(evidence/folder/'manifest.json',arcname=folder+'/manifest.json')
        for row in manifest:
            if not row.get('path'):
                continue
            path=evidence/folder/row['path']
            if hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:
                raise ValueError('Provider bytes changed')
            item={'path':folder+'/'+path.name,'sha256':row['sha256'],'bytes':row['bytes']}
            if 'error' in row:
                catalogue['retained_only_on_compute_and_private_local_evidence'].append(item)
            else:
                tar.add(path,arcname=item['path'])
                catalogue['included'].append(item)
    for path in evidence.glob('natomas_*.txt'):
        tar.add(path,arcname=path.name)
    tar.add(evidence/'fullmap-manifest.json',arcname='fullmap-manifest.json')
catalogue['retained_only_on_compute_and_private_local_evidence'].append({
    'path':'raw-fullmap/natomas_field_map.pdf',
    **{k:v for k,v in json.loads((evidence/'fullmap-manifest.json').read_text()).items() if k in ('sha256','bytes')}})
if archive.stat().st_size>=8_000_000:
    raise ValueError('Public source package exceeds 8 MB')
catalogue.update(archive_bytes=archive.stat().st_size,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
(evidence/'source-catalogue.json').write_text(json.dumps(catalogue,indent=2)+'\n')
print(json.dumps({k:v for k,v in catalogue.items() if k.startswith('archive')},indent=2))
