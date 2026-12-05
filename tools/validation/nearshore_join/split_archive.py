"""Split the retained complete scoring archive into independently valid bundles."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);a=p.parse_args();root=a.root
    manifest=json.loads((root/'archive-manifest.json').read_text())
    original=root/'scoring-bundle.tar.gz'
    if sha(original)!=manifest['scoring']['sha256']:raise ValueError('Original archive changed')
    expected={x['path']:x['sha256'] for x in manifest['scoring']['members']};seen=set();records={'primary':[],'diagnostic':[]}
    paths={key:root/(key+'-scoring.tar.gz') for key in records}
    with tarfile.open(original,'r:gz') as source,tarfile.open(paths['primary'],'w:gz') as primary,tarfile.open(paths['diagnostic'],'w:gz') as diagnostic:
        for member in source:
            if not member.isfile() or member.name in seen:raise ValueError('Unexpected archive member')
            data=source.extractfile(member).read();digest=hashlib.sha256(data).hexdigest()
            if digest!=expected[member.name]:raise ValueError('Member hash changed')
            key='diagnostic' if member.name.startswith('results/replays-g1/') and member.name.endswith('-reconstructed.jsonl') else 'primary'
            (diagnostic if key=='diagnostic' else primary).addfile(member,io.BytesIO(data));seen.add(member.name)
            records[key].append({'path':member.name,'bytes':len(data),'sha256':digest})
    if seen!=set(expected):raise ValueError('Missing original member')
    for key,path in paths.items():
        if path.stat().st_size>=8_000_000:raise ValueError('Notebook evidence size gate failed')
        manifest[key]={'path':str(path),'bytes':path.stat().st_size,'sha256':sha(path),'members':records[key]}
    manifest['public_archive_note']='Two independent tar.gz archives partition every member of original full scoring archive exactly once; primary includes192 selected trajectories and sources/geometry/receipts; diagnostic includes64 superseded asymmetric controls.'
    (root/'public-archive-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:{z:manifest[k][z] for z in ['bytes','sha256']} for k in paths}))


if __name__=='__main__':main()
