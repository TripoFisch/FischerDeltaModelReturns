"""Archive the frozen experiments without copying the 75 MB checkout twice."""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main(root, out):
    members = {}
    for lane in ('delta', 'delta-cycle'):
        folder = root/lane
        for path in folder.iterdir():
            if path.suffix in ('.json', '.npz', '.log'):
                members[lane+'/'+path.name] = path.read_bytes()
    with tarfile.open(root/'delta/source-delta-f2.tar.gz') as archive:
        for member in archive:
            if member.isfile() and (member.name.startswith('source/python/') and member.name.endswith('.py') or
                member.name.startswith('source/tools/validation/') and member.name.endswith(('.py','.json'))):
                members['f2/'+member.name.removeprefix('source/')] = archive.extractfile(member).read()
    for filename, prefix in [('cycle-overlay-f3.tar.gz','f3-overlay/'),('postprocess-delta-p1.tar.gz','p1-postprocessor/'),('hardening-v4.tar.gz','v4-hardening/')]:
        with tarfile.open(root/'delta'/filename) as archive:
            for member in archive:
                if member.isfile():
                    members[prefix+member.name] = archive.extractfile(member).read()
    for filename in ('audit.py','summarize.py','package_evidence.py'):
        members['reporting/'+filename] = (out/filename).read_bytes()
    manifest = {name: {'bytes':len(data),'sha256':digest(data)} for name,data in sorted(members.items())}
    artifact = out/'evidence.tar.gz'
    with tarfile.open(artifact,'w:gz',compresslevel=6) as archive:
        for name,data in sorted(members.items()):
            info=tarfile.TarInfo(name);info.size=len(data);info.mtime=0
            archive.addfile(info,io.BytesIO(data))
    receipt={'archive':artifact.name,'bytes':artifact.stat().st_size,'sha256':digest(artifact.read_bytes()),'members':manifest,
        'scope':'Complete event arrays, masks, score JSON, declarations, receipts and frozen Python/helper source. Original external forcing/native binary remain hash-addressed compute inputs; no claim they are embedded here. Post-experiment hardening is a separate overlay, never substituted into scored f2/f3 histories.'}
    (out/'evidence-manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='members'},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent)
    args=parser.parse_args();main(args.root,args.out)
