"""Stream completed runner files as a hash-checked tar; never write on runner."""
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import sys
import tarfile
import time
import tomllib
EXPECTED_JSON = globals().get('EXPECTED_JSON')
import h5py
from fdmr_plugins.dsm2 import driver,output

run=Path('/srv/fdmr-data/delta/sf-bay-delta/runs/20261206T0022Z')
region=Path('/home/fdmr/fdmr/regions/sf-bay-delta')
TABLES=('SCALAR','NODE_CONCENTRATION','RESERVOIR_CONCENTRATION','OUTPUT_CHANNEL','OUTPUT_RESERVOIR')
started=int(time.time())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files={}
qual=driver.read(run/'qual_ec.inp');hydro=driver.read(run/'hydro.inp')
tables={k:qual.rows(k) for k in TABLES}
for i,p in enumerate(sorted(set(qual.files+hydro.files))):files[f'original_inputs/{i:03d}-{p.name}']=p
dss={}
def dependency(value):
    if value.lower()=='constant':return value
    p=Path(value)
    if not p.is_absolute():p=run/p
    if p not in dss:
        name='dss/'+sha(p)[:16]+'-'+p.name;dss[p]=name;files[name]=p
    return dss[p]
rewrites=[]
for k in ('NODE_CONCENTRATION','RESERVOIR_CONCENTRATION'):
    for row in tables[k]:
        before=row['FILE'];row['FILE']=dependency(before);rewrites.append({'table':k,'name':row['NAME'],'before':before,'after':row['FILE']})
tf=output.tidefile(run);files['hydro.h5']=tf
operating=[]
with h5py.File(tf,'r') as h:
    for row in h['hydro/input/oprule_time_series']:
        before=row['file'].decode().rstrip('\x00 ')
        operating.append({'name':row['name'].decode().rstrip('\x00 '),'before':before,'after':dependency(before)})
for p in list(region.glob('*.toml'))+list((region/'river_channels').glob('*.json'))+list((region/'ground').glob('*.json')):files['region/'+p.relative_to(region).as_posix()]=p
allowed=(run,region,Path('/srv/fdmr-data/dsm2/inputs/input-2026-04-16'))
if any(not p.is_file() or p.is_symlink() or not any(p.resolve().is_relative_to(root) for root in allowed) for p in files.values()):raise ValueError('dependency outside public model whitelist')
if '--inventory' in sys.argv:
    print(json.dumps({'captured_at':started,'classification':'Public hydrology/model inputs and checked-in region configuration; excludes credentials, environment files and unrelated application data. Observation export is restricted to public CDEC specific conductance at declared given/held/MRZ gauges.','files':[{'archive_name':name,'source':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for name,p in files.items()]},indent=2));sys.exit(0)
if EXPECTED_JSON is None:raise ValueError('export requires the independently reviewed metadata whitelist')
expected={r['archive_name']:r for r in json.loads(EXPECTED_JSON)['files']}
if set(expected)!=set(files):raise ValueError('dependency set differs from reviewed whitelist')
for name,p in files.items():
    e=expected[name]
    if str(p)!=e['source'] or p.stat().st_size!=e['bytes'] or sha(p)!=e['sha256']:raise ValueError('source differs from reviewed whitelist: '+str(p))
cfg=tomllib.loads((region/'dsm2.toml').read_text())
selected_sites={e['site'] for e in cfg['assimilation']['stations']+cfg['assimilation']['held_out']+cfg['ec_checks']}|{'MRZ'}
db=sqlite3.connect('file:/srv/fdmr-data/store/fdmr.sqlite?mode=ro',uri=True)
db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
obs={}
for sid,site,unit in db.execute("SELECT id,site,unit FROM series WHERE source='cdec' AND parameter='specific_conductance'"):
    if site not in selected_sites:continue
    rows=list(db.execute('SELECT t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t>=? AND t<=? ORDER BY t',(sid,started-27*3600,started)))
    if rows:obs[site]={'unit':unit,'rows':rows}
db.close()
manifest={'schema':1,'kind':'salinity-input-closure','source_run':run.name,'source_run_root':str(run),'retired_run_root':str(run),'qual_tables':tables,'qual_rewrites':rewrites,'operating_rewrites':operating,'files':{},'capture_started':started,'interpretation':'Operational run completed before prospective research origin; bytes read/captured now, actual source forecast skill unverified. No future observed values available at capture.'}
with tarfile.open(fileobj=sys.stdout.buffer,mode='w|') as tar:
    for name,p in files.items():
        before=sha(p);size=p.stat().st_size;info=tarfile.TarInfo(name);info.size=size
        with p.open('rb') as f:tar.addfile(info,f)
        if sha(p)!=before or p.stat().st_size!=size:raise ValueError('source changed during capture: '+str(p))
        manifest['files'][name]={'source':str(p),'sha256':before,'bytes':size}
    manifest['capture_completed']=int(time.time())
    for name,value in [('observation-capture.json',{'capture_started':started,'sites':obs}),('manifest.json',manifest)]:
        payload=json.dumps(value,indent=2).encode();info=tarfile.TarInfo(name);info.size=len(payload);tar.addfile(info,io.BytesIO(payload))
