import concurrent.futures,hashlib,json,os,pathlib,subprocess,time
p=pathlib.Path(__file__).resolve().parent
r=p.parent
manifest=json.loads((p/'manifest.json').read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for name,expected in manifest['source_files'].items():assert sha(p/'source'/name)==expected,name
for scheme,record in manifest['extensions'].items():assert sha(pathlib.Path(record['path']))==record['sha256'],scheme
(p/'binary-before-execution.json').write_text(json.dumps({'extensions':manifest['extensions'],'manifest_sha256':sha(p/'manifest.json')},indent=2)+'\n')
results=p/'results';results.mkdir()
base_env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',RAYON_NUM_THREADS='1',PYTHONHASHSEED='0')
here=p/'source/tools/validation/gate_transport_candidate'
def run(scheme):
 command=['/home/fdmr/venv/bin/python',str(here/'coupled_run.py'),str(results/scheme),'--scheme',scheme]
 env=dict(base_env,PYTHONPATH=str(pathlib.Path(manifest['extensions'][scheme]['path']).parent))
 start=time.perf_counter()
 with (p/(scheme+'.stdout')).open('x') as log:
  result=subprocess.run(command,env=env,stdout=log,stderr=subprocess.STDOUT,check=False)
 return {'scheme':scheme,'command':command,'seconds':time.perf_counter()-start,'returncode':result.returncode}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:outcomes=list(pool.map(run,('DonorCell','LimitedLinearMinmod')))
(p/'runtimes.json').write_text(json.dumps(outcomes,indent=2)+'\n')
raw={f.relative_to(results).as_posix():{'sha256':sha(f),'bytes':f.stat().st_size} for f in results.rglob('*') if f.is_file()}
(p/'raw-manifest.json').write_text(json.dumps(raw,indent=2)+'\n')
assert sum(row['bytes'] for row in raw.values()) < 2000000000
command=['/home/fdmr/venv/bin/python',str(here/'coupled_score.py'),str(results),'--prior-research','/srv/fdmr-compute/research','--output',str(p/'comparison.json')]
result=subprocess.run(command,env=base_env,check=False)
assert all(row['returncode']==0 for row in outcomes)
raise SystemExit(result.returncode)
