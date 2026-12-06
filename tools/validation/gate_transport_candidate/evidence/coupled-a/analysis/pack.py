import gzip,hashlib,json,pathlib,shutil,tarfile
p=pathlib.Path(__file__).resolve().parents[1]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
source=p/'source/tools/validation/gate_coupling_prototype'
manifest=json.loads((source/'evidence/manifest.json').read_text())
members={m['path']:m for group in manifest['groups'] for m in group['members']}
groups={'primary':'d','refinement':'e','fine_grid':'f','fine_cfl':'g'}
extras=[]
for group,matrix in groups.items():
 for case in sorted((p/'results/DonorCell'/group).iterdir()):
  if case.name.endswith('-zero-dye'):continue
  previous=pathlib.Path('/srv/fdmr-compute/research')/f'gate-coupling-harness-20261206{matrix}/results'/case.name
  for original in sorted(previous.glob('*.npz')):
   key=f'matrix-{matrix}/results/{case.name}/{original.name}';expected=members[key]
   assert sha(original)==expected['sha256'] and original.stat().st_size==expected['bytes']
   current=case/original.name
   if not current.is_file() or sha(current)!=expected['sha256']:
    target=p/'reference-extras'/key;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original,target)
    extras.append({'path':target.relative_to(p).as_posix(),'original_member':key,'sha256':sha(target),'bytes':target.stat().st_size})
(p/'reference-extras.json').write_text(json.dumps(extras,indent=2)+'\n')
files=[p/'comparison.json',p/'sensitivity.json',p/'raw-manifest.json',p/'reference-extras.json']
# Interleave paired cases so compressed identical scientific fields remain nearby.
for identity in sorted(q.parent.relative_to(p/'results/DonorCell').as_posix() for q in (p/'results/DonorCell').rglob('witness.npz')):
 for scheme in ('DonorCell','LimitedLinearMinmod'):
  files.extend(sorted(f for f in (p/'results'/scheme/identity).iterdir() if f.is_file()))
files.extend([p/'results/DonorCell/results.json',p/'results/LimitedLinearMinmod/results.json'])
files.extend(sorted(f for f in (p/'reference-extras').rglob('*') if f.is_file()))
archive=p/'returned.tar.xz'
with tarfile.open(archive,'x:xz',preset=6) as tf:
 for file in files:tf.add(file,arcname=file.relative_to(p).as_posix())
parts=[]
with archive.open('rb') as stream:
 i=0
 while data:=stream.read(6000000):
  i+=1;name=f'returned.tar.xz.part{i:03}.gz';file=p/name
  with file.open('xb') as raw:
   with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as output:output.write(data)
  parts.append({'file':name,'sha256':sha(file),'bytes':file.stat().st_size,'uncompressed_sha256':hashlib.sha256(data).hexdigest(),'uncompressed_bytes':len(data)})
receipt={'archive_bytes':archive.stat().st_size,'archive_sha256':sha(archive),'parts':parts,'members':{f.relative_to(p).as_posix():{'sha256':sha(f),'bytes':f.stat().st_size} for f in files}}
(p/'archive.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'archive_bytes':receipt['archive_bytes'],'parts':len(parts),'members':len(files),'original_reference_extras':len(extras)}))
