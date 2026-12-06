"""Materialize whitelisted operational inputs and freeze new research forecasts."""
import argparse
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import time
from types import SimpleNamespace
from urllib.request import Request,urlopen
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import run
from methods import native_template
base=run.base;boundary=run.boundary
portable=run.module(HERE.parent/'assimilation/portable.py','prospective_portable')

def prepare(root,origin,end):
    package=root/'operational-package'
    manifest=json.loads((package/'manifest.json').read_text())
    obs=json.loads((package/'observation-capture.json').read_text())
    if manifest['capture_completed']>=origin:raise ValueError('input bundle captured after origin')
    # The original read-only capture is preserved; this new small DB exists only on compute.
    dbpath=package/'gauges.sqlite'
    if not dbpath.exists():
        db=sqlite3.connect(dbpath)
        db.executescript('CREATE TABLE series(id INTEGER PRIMARY KEY,source TEXT,site TEXT,parameter TEXT,unit TEXT); CREATE TABLE obs(series_id INTEGER,t INTEGER,value REAL,qualifier TEXT,fetched_at INTEGER);')
        for i,(site,s) in enumerate(obs['sites'].items(),1):
            if s['unit']!='uS/cm':raise ValueError('unexpected EC unit')
            db.execute('INSERT INTO series VALUES(?,?,?,?,?)',(i,'cdec',site,'specific_conductance',s['unit']))
            db.executemany('INSERT INTO obs VALUES(?,?,?,?,?)',[(i,*r) for r in s['rows']])
        db.commit();db.close()
    manifest['files']['gauges.sqlite']={'source':'observation-capture.json','sha256':base.sha(dbpath),'bytes':dbpath.stat().st_size,'method':'minimal research-only DB from original capture; no revisions or interpolated values'}
    runtime=Path('/srv/fdmr-compute/salinity/frozen-20261204/runtime')
    for source in runtime.rglob('*'):
        if source.is_file():
            name='runtime/'+source.relative_to(runtime).as_posix();target=package/name;target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists():shutil.copyfile(source,target)
            manifest['files'][name]={'source':str(source),'sha256':base.sha(target),'bytes':target.stat().st_size}
    base.save(package/'manifest.json',manifest)
    frozen=root/'operational-frozen'
    if not frozen.exists():portable.materialize(package,frozen)
    native=root/'native-prospective-s5';native.mkdir(exist_ok=True)
    url='https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?Stations=MRZ&SensorNums=100&dur_code=E&Start=2026-12-04&End=2026-12-06'
    raw=native/'MRZ-100-E-20261204-20261206.json'
    original=root/'native-prospective'
    if not raw.exists() and (original/raw.name).exists():
        shutil.copyfile(original/raw.name,raw);shutil.copyfile(original/'fetch-receipt.json',native/'fetch-receipt.json')
    if not raw.exists():
        started=int(time.time())
        with urlopen(Request(url,headers={'User-Agent':'FDMR-research-salinity-prospective/1'}),timeout=60) as response:
            payload=response.read();status=response.status
        raw.write_bytes(payload)
        base.save(native/'fetch-receipt.json',{'url':url,'status':status,'capture_started':started,'capture_completed':int(time.time()),'sha256':base.sha(raw),'bytes':len(payload)})
    receipt=json.loads((native/'fetch-receipt.json').read_text())
    if receipt['capture_completed']>=origin or receipt['status']!=200 or base.sha(raw)!=receipt['sha256']:raise ValueError('native capture deadline/status/hash gate')
    rows={}
    for row in json.loads(raw.read_text()):
        if row['stationId']!='MRZ' or row['SENSOR_NUM']!=100 or row['durCode']!='E' or row['units'].strip().upper()!='US/CM':raise ValueError('native source identity mismatch')
        t=boundary.utc(row['date'])
        if t<=min(origin-1800,receipt['capture_started']):rows[t]=row
    _,_,audit=boundary.prepare(rows,900,'gap-aware')
    latest=max(r['utc'] for r in audit['rows'] if r['retained'])
    if origin-latest>21600:raise ValueError('stale native boundary')
    # The template keeps exact UTC phase. No future sample closes its last slots.
    template,pattern,fills=native_template(audit['rows'],origin)
    # Include the origin anchor so the first two five-minute solver steps hold
    # the final pre-origin template value. Future quarter-hours retain exact phase.
    times=np.arange(origin,end+1,900);values=np.r_[pattern[-1],np.asarray(pattern)[np.arange(len(times)-1)%96]]
    np.savez_compressed(native/'forecast.npz',times=times,values=values,template_times=template,template_values=np.asarray(pattern))
    base.save(native/'forecast.json',{'capture_completed':receipt['capture_completed'],'latest_input_time':latest,'filled_slots':fills,'primary_receipts':{'MRZ':receipt},'native_QA':audit,'forecast_rule':'repeat exact previous UTC24h; missing template slots carry previous accepted value <=6h; no post-origin observations','forecast_sha256':base.sha(native/'forecast.npz')})
    return frozen,obs,manifest,native

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve()
    launch=json.loads((HERE/'launch-plan.json').read_text());plan=json.loads((HERE/'plan.json').read_text())
    origin=base.stamp(launch['origin']);end=base.stamp(launch['available_forcing_end'])
    frozen,obs,manifest,native=prepare(root,origin,end)
    out=root/'prospective-results-s5';out.mkdir(exist_ok=True)
    plan['retrospective']['classification']=launch['classification']
    paths=list(HERE.glob('*.py'))+[HERE/'plan.json',HERE/'launch-plan.json',root/'operational-package/manifest.json',root/'operational-package/observation-capture.json',native/'forecast.json',native/'forecast.npz',native/'MRZ-100-E-20261204-20261206.json']
    paths += list((run.CODE/'python').rglob('*.py'))+list((HERE.parent/'assimilation').glob('*.py'))
    import fdmr_py
    paths+=list(Path(fdmr_py.__file__).parent.glob('*.so'))
    base.save(out/'declaration.json',{'created_at':int(time.time()),'launch_plan':launch,'parent_plan':plan,'source_files':{str(x):base.sha(x) for x in paths},'operational_manifest':manifest,'observation_capture_started':obs['capture_started']})
    args=SimpleNamespace(frozen=frozen,primary=native,out=out,available_by=obs['capture_started'],native_forecast=native/'forecast.npz')
    selection={'selected':{'origin':origin,'end':end},'selection_has_no_model_values':True,'scope':'Explicit future origin frozen before execution; prospective research predictions, not production activation.'}
    run.execute(args,plan,selection)
    completed=int(time.time());receipt=json.loads((out/'retrospective-receipt.json').read_text())
    receipt.update(predictions_frozen_at=completed,completed_before_origin=completed<origin,prospective_targets_after=max(origin,completed),pending_verification=True,missing_horizon_hours=(base.stamp(launch['requested_end'])-end)/3600,storm_panel='unclassified future weather; no observed storm outcomes yet')
    base.save(out/'prospective-receipt.json',receipt)
    print(json.dumps({'completed_at':completed,'before_origin':completed<origin,'origin':origin,'end':end,'missing_horizon_hours':receipt['missing_horizon_hours']}),flush=True)

if __name__=='__main__':main()
