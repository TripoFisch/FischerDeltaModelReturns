"""Compact complete returned-field evidence; large conic systems stay hashed."""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path


def digest(data):return hashlib.sha256(data).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('compact',type=Path);p.add_argument('audit',type=Path)
    p.add_argument('audit_source',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--extra',action='append',type=Path,default=[])
    a=p.parse_args();a.output.mkdir(exist_ok=False)
    payload={};retained={}
    for f in sorted(a.root.rglob('*')):
        if not f.is_file() or f.is_relative_to(a.output) or f.relative_to(a.root).parts[0].startswith('public') or any(x in ('__pycache__','.pytest_cache') for x in f.relative_to(a.root).parts):continue
        name=f.relative_to(a.root).as_posix();data=f.read_bytes()
        retained[name]={'bytes':len(data),'sha256':digest(data)}
        if name.startswith('source-') and '/' in name:continue
        if f.name=='failed-cone.npz':continue
        selected=('/' not in name or f.suffix=='.json'
            or name.startswith(('development1/','scaled-development1/','diagnosis1/','interval-postmortem1/','refinement-diagnostic1/','full-postmortem1/')))
        if selected and f.suffix in ('.json','.log','.py','.gz','.npz'):
            payload['records/'+name]=data
    for f in sorted(a.compact.iterdir()):
        if f.is_file():payload['compact-inputs/'+f.name]=f.read_bytes()
    payload['independent/full-physical-audit.json']=a.audit.read_bytes()
    for directory in ('coastal_current_contest','coastal_join_cubic'):
        for f in sorted((a.audit_source/'tools/validation'/directory).glob('*.py')):
            payload['source/tools/validation/'+directory+'/'+f.name]=f.read_bytes()
        for f in sorted((a.audit_source/'tools/validation'/directory).glob('additive-budget-plan.json')):
            payload['source/tools/validation/'+directory+'/'+f.name]=f.read_bytes()
    for external in a.extra:
        if external.is_file():payload['independent/'+external.name]=external.read_bytes()
        else:
            for f in sorted(external.rglob('*')):
                if f.is_file() and f.suffix in ('.py','.json','.log','.gz','.npz') and '__pycache__' not in str(f):
                    payload['independent/'+external.name+'/'+f.relative_to(external).as_posix()]=f.read_bytes()
            # n3 freezes the full physical reader; n4 freezes the additive reader.
            # Combine their exact source closures and reject conflicting bytes.
            for f in sorted((external/'tools/validation').rglob('*')):
                if f.is_file() and f.suffix in ('.py','.json') and '__pycache__' not in str(f):
                    name='source/'+f.relative_to(external).as_posix();data=f.read_bytes()
                    if name in payload and payload[name]!=data:raise ValueError('Frozen source conflict: '+name)
                    payload[name]=data
    for name in ('audit_cubic_full_postmortem.py','additive_budget.py','additive-budget-plan.json'):
        if 'source/tools/validation/coastal_current_contest/'+name not in payload:
            raise ValueError('Missing public reproducer dependency: '+name)
    payload['source/reproduce.py']=Path(__file__).with_name('reproduce.py').read_bytes()
    payload['source/package.py.txt']=Path(__file__).read_bytes()
    payload['records/compute-retained-manifest.json']=json.dumps({'root':str(a.root),'files':retained,
        'scope':'All experiment systems and original arrays remain here; public package omits large conic systems while retaining every returned field needed for complete physical reproduction.'},indent=2).encode()+b'\n'
    groups=[];group={};size=0
    for name,data in sorted(payload.items()):
        if group and size+len(data)+1024>7_400_000:
            groups.append(group);group={};size=0
        group[name]=data;size+=len(data)+1024
    if group:groups.append(group)
    files={};archives={}
    for k,group in enumerate(groups,1):
        name=f'cubic-evidence-{k:02d}.tar.gz';target=a.output/name
        with tarfile.open(target,'w:gz') as tar:
            for filename,data in group.items():
                info=tarfile.TarInfo(filename);info.size=len(data);info.mtime=0
                tar.addfile(info,io.BytesIO(data));files[filename]={'bytes':len(data),'sha256':digest(data),'archive':name}
        if target.stat().st_size>=8_000_000:raise ValueError(f'Archive exceeds public cap: {target}')
        archives[name]={'bytes':target.stat().st_size,'sha256':digest(target.read_bytes())}
    manifest={'schema':1,'files':files,'archives':archives,'admitted':False,
        'scope':'Complete original returned cubic field and exact compact source support; physical consistency reproduction, not optimizer admission, radar skill or dye improvement.'}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'archives':archives,'payload_files':len(files),'total_archive_bytes':sum(x['bytes'] for x in archives.values())}))


if __name__=='__main__':main()
