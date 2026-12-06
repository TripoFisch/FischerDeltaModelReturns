"""Supplemental pre-origin primary baseline capture; model bytes unchanged."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen
import numpy as np
from methods import BASELINES,baselines

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--plan',type=Path,required=True);a=p.parse_args()
    out=a.root/'baseline-primary-s6';out.mkdir(exist_ok=False);plan=json.loads(a.plan.read_text());origin=1796526000
    if time.time()>=origin:raise ValueError('supplemental capture starts after origin')
    (out/'plan.json').write_text(json.dumps({'plan':plan,'frozen_at':int(time.time()),'code_sha256':sha(Path(__file__))},indent=2))
    url='https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?Stations='+','.join(plan['stations'])+'&SensorNums=100&dur_code=E&Start=2026-12-04&End=2026-12-06'
    started=int(time.time())
    with urlopen(Request(url,headers={'User-Agent':'FDMR-research-salinity-baseline/1'}),timeout=30) as response:raw=response.read();status=response.status
    completed=int(time.time());rawpath=out/'CDEC-held-100-E.json';rawpath.write_bytes(raw)
    receipt={'url':url,'status':status,'capture_started':started,'capture_completed':completed,'eligible':completed<origin,'raw_sha256':sha(rawpath),'bytes':len(raw),'classification':plan['classification']}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2))
    if completed>=origin or status!=200:raise ValueError('supplemental source missed preorigin availability gate')
    sites=plan['stations'];rows={s:[] for s in sites}
    for r in json.loads(raw):
        if r['stationId'] not in sites or r['SENSOR_NUM']!=100 or r['durCode']!='E' or r['units'].strip().upper()!='US/CM':raise ValueError('unexpected source identity')
        t=int(datetime.strptime(r['date'].strip(),'%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc).timestamp())+28800
        try:value=float(r['value'])
        except (ValueError,TypeError):value=None
        rows[r['stationId']].append([t,value,r.get('dataFlag'),completed])
    forecast=a.root/'prospective-results-s5/retrospective.npz'
    with np.load(forecast) as data:
        if sites!=data['station_sites'].tolist():raise ValueError('station support mismatch')
        targets=data['times'].copy()
    arrays={k:np.full((len(targets),len(sites)),np.nan) for k in BASELINES};qa={}
    for j,site in enumerate(sites):
        values,qa[site]=baselines(rows[site],origin,targets,completed)
        for k,v in values.items():arrays[k][:,j]=v
    np.savez_compressed(out/'baselines.npz',times=targets,sites=np.array(sites),**arrays)
    receipt.update(prediction_sha256=sha(forecast),baseline_sha256=sha(out/'baselines.npz'),qa=qa,common_predictor_pairs=int(np.logical_and.reduce([np.isfinite(v) for v in arrays.values()]).sum()),pairs_by_site={s:int(np.logical_and.reduce([np.isfinite(v[:,j]) for v in arrays.values()]).sum()) for j,s in enumerate(sites)})
    (out/'normalized-rows.json').write_text(json.dumps(rows,indent=2));(out/'receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)

if __name__=='__main__':main()
