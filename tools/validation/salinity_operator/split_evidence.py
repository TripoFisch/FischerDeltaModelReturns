"""Publish coherent evidence archives under the notebook's 8 MB asset limit."""
import hashlib
import io
import json
from pathlib import Path
import tarfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def split(lane, private):
    master = lane/'evidence.tar.gz'
    with tarfile.open(master) as archive:
        data = {m.name: archive.extractfile(m).read() for m in archive if m.isfile()}
    declaration=json.loads(data['delta/declaration.json'])
    groups={}
    used=set()
    for case in declaration['plan']['events']:
        names=[f'{run}/{case["name"]}{suffix}' for run in ('delta','delta-cycle') for suffix in ('.npz','.json')]
        groups['event-'+case['name']]=names
        used.update(names)
    groups['scores-support']=[name for name in data if name.startswith(('delta/','delta-cycle/')) and name not in used]
    used.update(groups['scores-support'])
    groups['frozen-source']=[name for name in data if name not in used]
    manifests={}
    for label,names in groups.items():
        path=lane/(label+'.tar.gz')
        with tarfile.open(path,'w:gz',compresslevel=6) as archive:
            for name in sorted(names):
                info=tarfile.TarInfo(name);info.size=len(data[name]);info.mtime=0
                archive.addfile(info,io.BytesIO(data[name]))
        assert path.stat().st_size < 8_000_000, (label,path.stat().st_size)
        manifests[path.name]={'bytes':path.stat().st_size,'sha256':sha(path.read_bytes()),
            'members':{name:{'bytes':len(data[name]),'sha256':sha(data[name])} for name in sorted(names)}}
    receipt={'archives':manifests,'member_count':len(data),'scope':'Eight bounded public archives reproduce every member of the private master. Six events each include both factorial and cycling trajectories/receipts; shared score/support and frozen-source files are separate.',
        'private_master_sha256':sha(master.read_bytes())}
    (lane/'evidence-manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    private.mkdir(parents=True,exist_ok=True)
    destination=private/'salinity-operator-master-evidence.tar.gz'
    destination.write_bytes(master.read_bytes())
    assert sha(destination.read_bytes())==receipt['private_master_sha256']
    master.unlink()
    return receipt


if __name__=='__main__':
    lane=Path(__file__).resolve().parent
    receipt=split(lane,lane.parents[2]/'../../outputs/whole-system-hour-f')
    print(json.dumps({k:{f:v for f,v in value.items() if f!='members'} for k,value in receipt['archives'].items()},indent=2))
