"""Create complete independently valid public evidence archives below8MB."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import tarfile


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    manifest={'source_sha256':sha(Path(__file__)),'archives':[]}
    def archive(name,members):
        target=a.out/name
        with tarfile.open(target,'w:gz') as t:
            for path,arc in members:t.add(path,arcname=arc)
        if target.stat().st_size>=8_000_000:raise ValueError('Public asset exceeds limit')
        manifest['archives'].append({'name':name,'sha256':sha(target),'bytes':target.stat().st_size,'members':[{'path':arc,'bytes':path.stat().st_size,'sha256':sha(path)} for path,arc in members]})
    pack=a.root/'results/public-pairs';files=sorted(pack.glob('*.npz'));group=[];size=0;number=0
    for f in files:
        if size+f.stat().st_size>7_700_000 and group:
            archive(f'radar-vectors-{number:02}.tar.gz',group);group=[];size=0;number+=1
        group.append((f,'pairs/'+f.name));size+=f.stat().st_size
    if group:archive(f'radar-vectors-{number:02}.tar.gz',group)
    receipt=json.loads((a.root/'specs-h3/receipt.json').read_text())
    for branch in ['control','E1','raw']:
        members=[]
        for c in receipt['cases']:
            if c['branch']!=branch:continue
            folder='reused-controls-h3' if branch=='control' else 'replays-h3'
            path=a.root/'results'/folder/(c['name']+'.jsonl');members.append((path,'trajectories/'+path.name))
        archive('dye-'+branch+'.tar.gz',members)
    members=[(pack/'manifest.json','pairs/manifest.json'),(a.root/'specs-h3/receipt.json','replays/receipt.json'),(a.root/'results/replays-h3/execution.json','replays/execution.json'),
             (a.root/'results/fields-h2/receipt.json','fields/receipt.json'),(a.root/'results/radar-h2/results.json','radar/results.json'),(a.root/'results/replay-scores-h4/results.json','replays/results.json'),
             (a.root/'results/replay-scores-h4/curves.json','replays/curves.json'),(a.root/'results/inventory.json','inputs/inventory.json')]
    source=a.root/'source-h4/tools/validation/coastal_currents'
    members.extend((f,'source/'+f.name) for f in source.iterdir() if f.is_file())
    archive('analysis-and-source.tar.gz',members)
    (a.out/'archive-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'archives':len(manifest['archives']),'bytes':sum(x['bytes'] for x in manifest['archives']),'max_bytes':max(x['bytes'] for x in manifest['archives'])}))


if __name__=='__main__':main()
