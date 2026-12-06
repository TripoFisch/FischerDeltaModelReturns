import hashlib,json,os,pathlib,subprocess,time
p=pathlib.Path(__file__).resolve().parent
r=p.parent
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
manifest=json.loads((p/'manifest.json').read_text())
for name,expected in manifest['native_source_files'].items():assert sha(r/'candidate-native-e'/name)==expected,name
for name,expected in manifest['scorer_files'].items():assert sha(p/'scorer'/name)==expected,name
assert sha(p/'scorer/plan.json')==manifest['comparison_plan_sha256']
assert sha(p/'scorer/prior-returned-manifest.json')==manifest['prior_manifest_sha256']
env=dict(os.environ,CARGO_BUILD_JOBS='2',RUST_TEST_THREADS='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',RAYON_NUM_THREADS='1',CARGO_TARGET_DIR=str(r/'target-candidate-c'))
command=['/home/fdmr/.cargo/bin/cargo','test','--release','--offline','--manifest-path',str(r/'candidate-native-e/Cargo.toml'),'-p','fdmr-math','--features','layered','--lib','--no-run','--message-format=json']
build=subprocess.run(command,env=env,capture_output=True,text=True,check=False)
(p/'build.stdout').write_text(build.stdout);(p/'build.stderr').write_text(build.stderr);assert build.returncode==0
rows=[json.loads(line) for line in build.stdout.splitlines() if line.startswith('{')]
executables=[pathlib.Path(row['executable']) for row in rows if row.get('reason')=='compiler-artifact' and row.get('executable') and row.get('profile',{}).get('test')]
assert len(executables)==1
exe=executables[0]
(p/'binary-before-execution.json').write_text(json.dumps({'path':str(exe),'sha256':sha(exe),'source_manifest_sha256':sha(p/'manifest.json'),'size':exe.stat().st_size},indent=2)+'\n')
results=p/'results';results.mkdir()
runtimes=[]
for scheme in ('DonorCell','LimitedLinearMinmod'):
 command=[str(exe),'layered::transport_controls::export_transport_controls','--exact','--ignored','--nocapture']
 start=time.perf_counter()
 with (p/(scheme+'.stdout')).open('x') as log:
  result=subprocess.run(command,env=dict(env,FDMR_TRANSPORT_SCHEME=scheme,FDMR_TRANSPORT_CONTROLS_OUT=str(results/scheme)),stdout=log,stderr=subprocess.STDOUT,check=False)
 runtimes.append(dict(scheme=scheme,seconds=time.perf_counter()-start,returncode=result.returncode,command=command))
 (p/'runtimes.json').write_text(json.dumps(runtimes,indent=2)+'\n')
 assert sum(f.stat().st_size for f in results.rglob('*') if f.is_file())<1000000000
raw={f.relative_to(results).as_posix():{'sha256':sha(f),'bytes':f.stat().st_size} for f in results.rglob('*') if f.is_file()}
(p/'raw-manifest.json').write_text(json.dumps(raw,indent=2)+'\n')
command=['/home/fdmr/venv/bin/python',str(p/'scorer/compare.py'),str(results),'--prior-manifest',str(p/'scorer/prior-returned-manifest.json'),'--output',str(p/'comparison.json')]
result=subprocess.run(command,env=env,check=False)
assert all(row['returncode']==0 for row in runtimes)
raise SystemExit(result.returncode)
