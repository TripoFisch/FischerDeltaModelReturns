import gzip,hashlib,json,pathlib,tarfile
p=pathlib.Path(__file__).resolve().parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
archive=p/'returned.tar.gz'
with tarfile.open(archive,'x:gz') as tf:tf.add(p/'results',arcname='results')
parts=[]
with archive.open('rb') as stream:
 i=0
 while data:=stream.read(6000000):
  i+=1;name=f'returned.tar.gz.part{i:03}.gz';file=p/name
  with file.open('xb') as raw:
   with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as output:output.write(data)
  parts.append({'file':name,'bytes':file.stat().st_size,'sha256':sha(file),'uncompressed_bytes':len(data),'uncompressed_sha256':hashlib.sha256(data).hexdigest()})
manifest={'archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,'raw_manifest_sha256':sha(p/'raw-manifest.json'),'parts':parts}
(p/'archive.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest))
