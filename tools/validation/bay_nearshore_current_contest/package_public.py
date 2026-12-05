"""Package the control diagnostic without duplicating environmental archives."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('executed',type=Path)
    p.add_argument('geometry',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    payload=a.output/'payload'
    shutil.copytree(a.executed,payload,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ['geometry_snapshot.py','plot_ownership.py','reproduce.py','package_public.py','test_contract.py']:
        shutil.copyfile(Path(__file__).with_name(name),payload/name)
    shutil.copyfile(a.geometry,payload/'geometry.npz')
    shutil.copyfile(Path(str(a.geometry)+'.json'),payload/'geometry.npz.json')
    files=sorted(p for p in payload.rglob('*') if p.is_file())
    # A 6MB uncompressed bound guarantees each gzip archive stays below8MB;
    # every individual member is checked, with no rewriting of pair arrays.
    groups=[[]]
    size=0
    for file in files:
        assert file.stat().st_size<6_000_000
        if size+file.stat().st_size>6_000_000:
            groups.append([]);size=0
        groups[-1].append(file);size+=file.stat().st_size
    archives=[]
    for i,group in enumerate(groups):
        path=a.output/f'bay-controls-{i:02d}.tar.gz'
        with tarfile.open(path,'w:gz') as archive:
            for file in group:archive.add(file,arcname=file.relative_to(payload).as_posix())
        assert path.stat().st_size<8_000_000
        archives.append({'file':path.name,'sha256':sha(path),'bytes':path.stat().st_size})
    manifest={'schema':1,'scope':'Full Bay control pair arrays, coverage/geometry proof and fixed methods; original shared NCSS/environmental archives referenced by frozen hashes rather than copied.',
              'results_sha256':sha(payload/'results.json'),
              'files':[{'file':p.relative_to(payload).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in files],
              'artifacts':archives}
    (a.output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for name in ['results.json','coverage.json','completion.json','preparation.json']:
        shutil.copyfile(payload/name,a.output/name)
    print(json.dumps({'manifest_sha256':sha(a.output/'manifest.json'),'files':len(files),'archives':archives}))


if __name__=='__main__':
    main()
