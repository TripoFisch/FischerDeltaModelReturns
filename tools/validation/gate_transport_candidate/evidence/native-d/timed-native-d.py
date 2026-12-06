import json,os,pathlib,subprocess,time
p=pathlib.Path(__file__).resolve().parent
rows=[]
for scheme,target,source in [('baseline','target-baseline-c','baseline-c'),('candidate-default','target-candidate-c','candidate-native-c')]:
 for repeat in range(4):
  filename=p/f'{scheme}-identity-d-{repeat}.csv'
  env=dict(os.environ,CARGO_TARGET_DIR=str(p/target),FDMR_IDENTITY_OUT=str(filename))
  command=['/home/fdmr/.cargo/bin/cargo','test','--release','--offline','--manifest-path',str(p/source/'Cargo.toml'),'-p','fdmr-math','--features','layered','--test','transport_baseline_identity','--','--nocapture']
  start=time.perf_counter(); result=subprocess.run(command,env=env,check=False); seconds=time.perf_counter()-start
  rows.append(dict(scheme=scheme,repeat=repeat,seconds=seconds,returncode=result.returncode,scope='cargo test plus CSV I/O; repeat0 includes compilation; later repetitions warm; not a kernel-only benchmark'))
  if result.returncode: break
 if result.returncode: break
(p/'runtime-receipt-d.json').write_text(json.dumps(rows,indent=2)+'\n')
assert all(r['returncode']==0 for r in rows) and len(rows)==8
b=(p/'baseline-identity-d-0.csv').read_bytes()
import hashlib
receipt={'equal':True,'records':len(b.splitlines()),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'files':{}}
for filename in sorted(p.glob('*-identity-d-*.csv')):
 value=filename.read_bytes();receipt['files'][filename.name]=hashlib.sha256(value).hexdigest();assert value==b
(p/'identity-receipt-d.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
